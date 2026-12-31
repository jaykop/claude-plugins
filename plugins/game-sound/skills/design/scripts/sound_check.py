"""게임 소리 파일의 수치 검사. 듣지 않고 확인할 수 있는 항목만 검사하고, 좋은 소리인지는 판단하지 않는다.

사용법:
  python sound_check.py <파일 또는 폴더> [...] [--kind oneshot|hit|ui|loop|music] [--json]

  --kind         oneshot 기본값. hit은 타격 시점, ui는 반응 시점, loop와 music은 이음매를 추가로 검사
  --max-lead-ms  hit과 ui에서 첫 큰 소리까지 허용하는 시간(ms). 기본값 10
  --ceiling      트루 피크 상한(dBTP). 기본값 -1.0

필요한 것: Python 3.9 이상, numpy. PCM WAV가 아닌 파일은 soundfile 또는 ffmpeg로 디코딩한다.
종료 코드: 0 이상 없음, 1 FLAG 있음, 2 읽지 못한 파일 있음. NOTE는 종료 코드에 영향 없음.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import struct
import subprocess
import sys
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

AUDIO_EXTS = {".wav", ".ogg", ".mp3", ".flac", ".opus", ".m4a", ".aif", ".aiff"}
LOOP_KINDS = ("loop", "music")

# FLAG 기준
CEILING_MARGIN_DB = 0.1     # 디더와 측정 오차 허용치
DC_LIMIT = 0.002
ENDING_LIMIT_DB = -40.0     # 마지막 1ms의 피크 대비 레벨
STEREO_CORR_LIMIT = -0.2
SEAM_STEP_RATIO = 2.0       # 이음매의 샘플 차이 / 파일 내부 99.9 백분위 차이
SEAM_DROP_MARGIN_DB = 1.0

# NOTE 기준
LOW_TONE_SHARE = 30.0       # 한 음에 몰린 에너지(%)
LOW_TONE_HZ = 250.0
SMALL_SPEAKER_LOSS_DB = 10.0
UI_MAX_SECONDS = 0.6
VARIANT_LEVEL_DB = 1.5
VARIANT_LEAD_MS = 20.0


def db(value: float) -> float:
    return 20.0 * float(np.log10(max(value, 1e-9)))


# ── 읽기 ──────────────────────────────────────────────

def _read_pcm_wav(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as f:
        channels, width, rate = f.getnchannels(), f.getsampwidth(), f.getframerate()
        raw = f.readframes(f.getnframes())
    if width == 1:
        data = (np.frombuffer(raw, np.uint8).astype(np.float64) - 128.0) / 128.0
    elif width == 2:
        data = np.frombuffer(raw, "<i2").astype(np.float64) / 32768.0
    elif width == 3:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32)
        value = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        data = np.where(value >= 1 << 23, value - (1 << 24), value) / float(1 << 23)
    else:
        data = np.frombuffer(raw, "<i4").astype(np.float64) / float(1 << 31)
    return data.reshape(-1, channels), rate


def _read_ffmpeg(path: Path) -> tuple[np.ndarray, int]:
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        raise RuntimeError("soundfile 또는 ffmpeg가 필요한 형식")
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
         "stream=sample_rate,channels", "-of", "json", str(path)],
        capture_output=True, check=True, timeout=30)
    stream = json.loads(probe.stdout)["streams"][0]
    rate, channels = int(stream["sample_rate"]), int(stream["channels"])
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-map", "0:a:0", "-f", "f32le", "-"],
        capture_output=True, check=True, timeout=120).stdout
    return np.frombuffer(raw, "<f4").astype(np.float64).reshape(-1, channels), rate


def read_audio(path: Path) -> tuple[np.ndarray, int]:
    """[샘플, 채널] 배열과 샘플 레이트 반환."""
    try:
        import soundfile
        data, rate = soundfile.read(str(path), always_2d=True)
        return data, int(rate)
    except ImportError:
        pass
    if path.suffix.lower() == ".wav":
        try:
            return _read_pcm_wav(path)
        except wave.Error:
            pass  # float WAV와 WAVE_FORMAT_EXTENSIBLE은 ffmpeg로 처리
    return _read_ffmpeg(path)


def read_smpl_loop(path: Path) -> tuple[int, int] | None:
    """WAV smpl 청크의 첫 루프 구간을 기록된 값 그대로 반환. 끝 값의 포함 여부는 엔진마다 다르다."""
    if path.suffix.lower() != ".wav":
        return None
    raw = path.read_bytes()
    pos = 12
    while pos + 8 <= len(raw):
        tag, size = raw[pos:pos + 4], struct.unpack("<I", raw[pos + 4:pos + 8])[0]
        if tag == b"smpl" and size >= 60 and struct.unpack("<I", raw[pos + 36:pos + 40])[0]:
            return struct.unpack("<II", raw[pos + 52:pos + 60])
        pos += 8 + size + (size & 1)
    return None


# ── 측정 ──────────────────────────────────────────────

def k_weight(x: np.ndarray, rate: int) -> np.ndarray:
    """BS.1770 K 가중치 필터. 주파수 영역에서 계산하고, 순환을 막기 위해 0.5초를 덧붙인다."""
    n = len(x) + rate // 2
    z = np.exp(-2j * np.pi * np.fft.rfftfreq(n))

    k = np.tan(np.pi * 1681.974450955533 / rate)
    q, vh = 0.7071752369554196, 10 ** (3.999843853973347 / 20)
    vb = vh ** 0.4996667741545416
    shelf = ((vh + vb * k / q + k * k) + 2 * (k * k - vh) * z + (vh - vb * k / q + k * k) * z ** 2) / (
        (1 + k / q + k * k) + 2 * (k * k - 1) * z + (1 - k / q + k * k) * z ** 2)

    k, q = np.tan(np.pi * 38.13547087602444 / rate), 0.5003270373238773
    a0 = 1 + k / q + k * k
    highpass = (1 - 2 * z + z ** 2) / (1 + 2 * (k * k - 1) / a0 * z + (1 - k / q + k * k) / a0 * z ** 2)

    spectrum = np.fft.rfft(x, n, axis=0) * (shelf * highpass)[:, None]
    return np.fft.irfft(spectrum, n, axis=0)[:len(x)]


def block_energy(x: np.ndarray, rate: int, hop_s: float) -> np.ndarray:
    """K 가중치를 적용한 400ms 구간별 에너지."""
    y = k_weight(x, rate)
    total = np.concatenate([[0.0], np.cumsum(np.sum(y * y, axis=1))])
    window, hop = int(0.4 * rate), max(1, int(hop_s * rate))
    start = np.arange(0, max(1, len(y) - window + 1), hop)
    return (total[np.minimum(start + window, len(y))] - total[start]) / window


def loudness_max(x: np.ndarray, rate: int) -> float:
    """가장 큰 400ms 구간의 음량(LUFS). 400ms보다 짧은 소리는 앞뒤에 무음을 붙여 측정한다."""
    pad = np.zeros((int(0.4 * rate), x.shape[1]))
    energy = block_energy(np.concatenate([pad, x, pad]), rate, 0.01)
    return -0.691 + 10 * float(np.log10(max(energy.max(), 1e-12)))


def loudness_integrated(x: np.ndarray, rate: int) -> float:
    """게이트를 적용한 전체 음량(LUFS)."""
    energy = block_energy(x, rate, 0.1)
    kept = energy[-0.691 + 10 * np.log10(np.maximum(energy, 1e-12)) > -70.0]
    if not len(kept):
        return -70.0
    gate = -0.691 + 10 * np.log10(kept.mean()) - 10.0
    kept = kept[-0.691 + 10 * np.log10(kept) > gate]
    return -0.691 + 10 * float(np.log10(kept.mean()))


def true_peak_db(x: np.ndarray) -> float:
    """4배 오버샘플링한 피크(dBTP)."""
    peak = float(np.abs(x).max())
    taps = np.arange(-24, 24)
    for phase in (0.25, 0.5, 0.75):
        t = taps + phase
        kernel = np.sinc(t) * np.cos(np.pi * t / 49.0) ** 2
        for channel in x.T:
            peak = max(peak, float(np.abs(np.convolve(channel, kernel)).max()))
    return db(peak)


def highpass_200(x: np.ndarray, rate: int) -> np.ndarray:
    """노트북과 휴대폰 스피커를 대신하는 200Hz 4차 하이패스."""
    f = np.fft.rfftfreq(len(x), 1.0 / rate)
    gain = 1.0 / np.sqrt(1.0 + (200.0 / np.maximum(f, 1e-6)) ** 8)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * gain[:, None], len(x), axis=0)


def count_events(envelope: np.ndarray, rate: int) -> int:
    """피크 -40dB를 넘는 소리 덩어리의 수. 100ms 미만의 틈은 같은 덩어리로 간주한다."""
    window = max(1, int(0.01 * rate))
    n = max(1, len(envelope) // window)
    frames = np.sqrt(np.mean(np.resize(envelope, n * window).reshape(n, window) ** 2, axis=1))
    loud = np.nonzero(frames > frames.max() * 0.01)[0]
    return 1 + int(np.sum(np.diff(loud) > 10)) if len(loud) else 0


def seam_stats(x: np.ndarray, rate: int) -> dict:
    """루프의 끝과 처음이 만나는 지점의 샘플 차이와 음량 차이."""
    steps = np.abs(np.diff(x, axis=0)).max(axis=1)
    seam = float(np.abs(x[0] - x[-1]).max())
    mono = x.mean(axis=1)
    frame = max(1, int(0.02 * rate))
    n = len(mono) // frame
    blocks = 10 * np.log10(np.mean(mono[:n * frame].reshape(n, frame) ** 2, axis=1) + 1e-12)
    head = 10 * np.log10(np.mean(mono[:frame] ** 2) + 1e-12)
    tail = 10 * np.log10(np.mean(mono[-frame:] ** 2) + 1e-12)
    inside = np.diff(blocks)
    return {
        "seam_step_ratio": round(seam / max(float(np.percentile(steps, 99.9)), 1e-9), 2),
        "seam_level_db": round(float(head - tail), 1),
        "inside_drop_db": round(float(-inside.min()) if len(inside) else 0.0, 1),
    }


def analyze(path: Path, kind: str, max_lead_ms: float, ceiling: float) -> dict:
    x, rate = read_audio(path)
    result: dict = {"file": str(path), "kind": kind, "flags": [], "notes": []}
    flags, notes = result["flags"], result["notes"]
    if not len(x) or not np.any(x):
        flags.append("빈 파일 또는 무음")
        return result
    if not np.all(np.isfinite(x)):
        flags.append("NaN 또는 Inf 샘플")
        return result

    if kind in LOOP_KINDS:
        loop = read_smpl_loop(path)
        result["loop"] = loop
        if loop and 0 <= loop[0] < loop[1] <= len(x):
            x = x[loop[0]:loop[1]]
        elif loop:
            flags.append(f"smpl 루프 구간 {loop}이 파일 길이 {len(x)}를 벗어남")

    envelope = np.abs(x).max(axis=1)
    mono = x.mean(axis=1)
    peak = float(envelope.max())
    power = np.abs(np.fft.rfft(mono)) ** 2
    freq = np.fft.rfftfreq(len(mono), 1.0 / rate)
    total = max(float(power.sum()), 1e-20)
    audible = np.where(freq >= 40.0, power, 0.0)
    tone_hz = float(freq[int(audible.argmax())])
    near_tone = (freq > tone_hz / 1.06) & (freq < tone_hz * 1.06)
    last = max(1, int(0.001 * rate))

    result.update({
        "seconds": round(len(x) / rate, 3),
        "rate": rate,
        "channels": x.shape[1],
        "true_peak_db": round(true_peak_db(x), 2),
        "loudness_max": round(loudness_max(x, rate), 1),
        "lead_ms": round(1000.0 * int(np.argmax(envelope >= peak * 10 ** (-10 / 20))) / rate, 1),
        "peak_ms": round(1000.0 * int(envelope.argmax()) / rate, 1),
        "ending_db": round(db(float(envelope[-last:].max()) / peak), 1),
        "dc": round(float(mono.mean()), 5),
        "clipped": int((np.abs(x) >= 0.9999).sum()),
        "low_pct": round(100 * float(power[freq < 250].sum()) / total),
        "mid_pct": round(100 * float(power[(freq >= 250) & (freq < 4000)].sum()) / total),
        "high_pct": round(100 * float(power[freq >= 4000].sum()) / total),
        "tone_pct": round(100 * float(power[near_tone].sum()) / total),
        "tone_hz": round(tone_hz),
        "events": count_events(envelope, rate),
    })
    result["small_speaker_loss_db"] = max(0.0, round(
        result["loudness_max"] - loudness_max(highpass_200(x, rate), rate), 1))
    if x.shape[1] == 2 and np.all(x.std(axis=0) > 1e-9):
        result["stereo_corr"] = round(float(np.corrcoef(x.T)[0, 1]), 2)

    if result["true_peak_db"] > ceiling + CEILING_MARGIN_DB:
        flags.append(f"트루 피크 {result['true_peak_db']:+.1f}dBTP (상한 {ceiling:+.1f})")
    if result["clipped"]:
        flags.append(f"최댓값에 닿은 샘플 {result['clipped']}개")
    if abs(result["dc"]) > DC_LIMIT:
        flags.append(f"DC 오프셋 {result['dc']:+.4f}")
    if result.get("stereo_corr", 1.0) < STEREO_CORR_LIMIT:
        flags.append(f"좌우 상관 {result['stereo_corr']:+.2f}, 모노 재생에서 상쇄됨")

    if kind in LOOP_KINDS:
        result["loudness_integrated"] = round(loudness_integrated(x, rate), 1)
        result.update(seam_stats(x, rate))
        if result["seam_step_ratio"] > SEAM_STEP_RATIO:
            flags.append(f"루프 이음매의 파형 차이가 내부의 {result['seam_step_ratio']}배")
        if -result["seam_level_db"] > result["inside_drop_db"] + SEAM_DROP_MARGIN_DB:
            flags.append(f"루프 이음매에서 음량이 {-result['seam_level_db']:.1f}dB 낮아짐")
    else:
        if result["ending_db"] > ENDING_LIMIT_DB:
            flags.append(f"끝이 잘림 (마지막 1ms {result['ending_db']:.0f}dB)")
        if kind in ("hit", "ui") and result["lead_ms"] > max_lead_ms:
            flags.append(f"첫 큰 소리까지 {result['lead_ms']:.0f}ms (허용 {max_lead_ms:.0f}ms)")
        if kind == "ui" and result["seconds"] > UI_MAX_SECONDS:
            notes.append(f"UI 소리의 길이 {result['seconds']:.2f}초")
        if result["events"] > 1:
            notes.append(f"소리 덩어리 {result['events']}개")
        if result["tone_pct"] >= LOW_TONE_SHARE and tone_hz < LOW_TONE_HZ:
            notes.append(f"에너지의 {result['tone_pct']}%가 {tone_hz:.0f}Hz 한 음에 몰림. 타격음이면 빈 통처럼 들릴 수 있고, 음정이 있는 소리면 정상")
    if result["small_speaker_loss_db"] > SMALL_SPEAKER_LOSS_DB:
        notes.append(f"작은 스피커에서 {result['small_speaker_loss_db']:.0f}dB 작아짐")
    return result


def compare_variants(results: list[dict]) -> list[str]:
    """이름이 <id>_v<번호>인 파일끼리 음량과 타격 시점의 차이 비교."""
    groups: dict[tuple[str, str], list[dict]] = {}
    for r in results:
        path = Path(r["file"])
        match = re.fullmatch(r"(.+)_v\d+", path.stem)
        if match and "lead_ms" in r:
            groups.setdefault((str(path.parent), match[1]), []).append(r)
    lines = []
    for (_, name), items in sorted(groups.items()):
        if len(items) < 2:
            continue
        level = np.ptp([r["loudness_max"] for r in items])
        lead = np.ptp([r["lead_ms"] for r in items])
        if level > VARIANT_LEVEL_DB:
            lines.append(f"{name}: 변형 {len(items)}개의 음량 차이 {level:.1f}dB")
        if lead > VARIANT_LEAD_MS:
            lines.append(f"{name}: 변형 {len(items)}개의 타격 시점 차이 {lead:.0f}ms")
    return lines


def collect(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for item in map(Path, paths):
        if item.is_dir():
            files += sorted(p for p in item.rglob("*") if p.suffix.lower() in AUDIO_EXTS)
        else:
            files.append(item)
    return files


def format_row(r: dict) -> str:
    name = Path(r["file"]).name
    if "seconds" not in r:
        return name
    row = (f"{name}  {r['seconds']:.2f}s {r['rate']}Hz x{r['channels']}"
           f"  TP {r['true_peak_db']:+.1f}  최대음량 {r['loudness_max']:.1f}"
           f"  어택 {r['lead_ms']:.0f}ms 피크 {r['peak_ms']:.0f}ms"
           f"  저/중/고 {r['low_pct']}/{r['mid_pct']}/{r['high_pct']}%"
           f"  한 음 {r['tone_pct']}%@{r['tone_hz']}Hz  소형 스피커 손실 {r['small_speaker_loss_db']:.1f}dB")
    if "loudness_integrated" in r:
        row += f"  전체음량 {r['loudness_integrated']:.1f}  이음매 x{r['seam_step_ratio']}"
    return row


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="게임 소리 파일의 수치 검사")
    parser.add_argument("paths", nargs="+")
    parser.add_argument("--kind", choices=("oneshot", "hit", "ui", "loop", "music"), default="oneshot")
    parser.add_argument("--max-lead-ms", type=float, default=10.0)
    parser.add_argument("--ceiling", type=float, default=-1.0)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    files = collect(args.paths)
    if not files:
        print("소리 파일 없음", file=sys.stderr)
        return 2

    def run(path: Path) -> dict:
        try:
            return analyze(path, args.kind, args.max_lead_ms, args.ceiling)
        except Exception as error:  # 파일 하나의 실패로 나머지 검사를 중단하지 않음
            return {"file": str(path), "error": f"{type(error).__name__}: {error}", "flags": [], "notes": []}

    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(run, files))
    variants = compare_variants(results)

    if args.json:
        print(json.dumps({"files": results, "variants": variants}, ensure_ascii=False, indent=1))
    else:
        for r in results:
            if "error" in r:
                print(f"{Path(r['file']).name}\n  ERROR {r['error']}")
                continue
            print(format_row(r))
            for text in r["flags"]:
                print(f"  FLAG {text}")
            for text in r["notes"]:
                print(f"  NOTE {text}")
        for text in variants:
            print(f"NOTE {text}")
        flagged = sum(bool(r["flags"]) for r in results)
        failed = sum("error" in r for r in results)
        print(f"파일 {len(results)}개, FLAG {flagged}개, 읽기 실패 {failed}개. 수치만 확인했고 듣지는 않았다.")
    if any("error" in r for r in results):
        return 2
    return 1 if any(r["flags"] for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
