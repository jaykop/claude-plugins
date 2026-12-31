#!/usr/bin/env python3
"""캡처의 영역별 밝기와 채도를 잰다. 아트 디렉터 고문이 인물과 배경의 차이를 비교할 때 사용한다.

사용법:
  python region_stats.py <캡처.png> --box "이름=x,y,너비,높이" [--box ...] [--gray <흑백.png>] [--crop <이름>=<저장.png>] [--scale N]

밝기는 sRGB 값에 Rec.709 가중치를 적용한 0~255 값이다. 화면에서 느끼는 밝기와 비슷하지만 물리적인 빛의 양은 아니다.
채도는 HSV의 S(0~1)이다. 영역이 둘 이상이면 첫 영역과 나머지의 평균 밝기 차이도 출력한다.
표준 라이브러리만 사용하고, 8비트 RGB와 RGBA, 회색조 PNG(인터레이스 없음)만 읽는다.
"""
import argparse
import struct
import sys
import zlib


def read_png(path):
    """(너비, 높이, 채널 수, 행 목록)을 반환한다."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("PNG 파일이 아님")
    pos, idat, head = 8, [], None
    while pos < len(data):
        size, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + size]
        if kind == b"IHDR":
            head = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat.append(body)
        elif kind == b"IEND":
            break
        pos += 12 + size
    w, h, depth, color, _, _, interlace = head
    channels = {0: 1, 2: 3, 4: 2, 6: 4}.get(color)
    if depth != 8 or channels is None or interlace:
        raise ValueError("8비트 RGB·RGBA·회색조(인터레이스 없음)만 지원함")
    raw = zlib.decompress(b"".join(idat))
    stride, rows, prev, p = w * channels, [], bytearray(w * channels), 0
    for _ in range(h):
        kind, line = raw[p], bytearray(raw[p + 1:p + 1 + stride])
        p += 1 + stride
        if kind == 1:
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 255
        elif kind == 2:
            line = bytearray((a + b) & 255 for a, b in zip(line, prev))
        elif kind == 3:
            for i in range(stride):
                left = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 255
        elif kind == 4:
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                b = prev[i]
                c = prev[i - channels] if i >= channels else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line)
        prev = line
    return w, h, channels, rows


def write_png(path, w, h, channels, rows):
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    color = {1: 0, 3: 2, 4: 6}[channels]
    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, color, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def rgb(row, x, channels):
    i = x * channels
    return (row[i],) * 3 if channels < 3 else (row[i], row[i + 1], row[i + 2])


def luma(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def percentile(values, q):
    return values[min(len(values) - 1, int(q * len(values)))]


def parse_named(text, what):
    name, sep, value = text.rpartition("=") if what == "box" else text.partition("=")
    if not sep or not name:
        raise SystemExit("형식 오류: {} (이름=값)".format(text))
    return name, value


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="캡처의 영역별 밝기와 채도")
    ap.add_argument("png")
    ap.add_argument("--box", action="append", default=[], help="이름=x,y,너비,높이")
    ap.add_argument("--gray", help="흑백으로 바꾼 그림을 저장할 경로")
    ap.add_argument("--crop", action="append", default=[], help="영역 이름=저장할 경로")
    ap.add_argument("--scale", type=int, default=1, help="--crop의 확대 배율(정수, 보간 없음)")
    args = ap.parse_args()
    try:
        w, h, ch, rows = read_png(args.png)
    except (OSError, ValueError, zlib.error) as e:
        print("읽기 실패: {}".format(e), file=sys.stderr)
        return 1
    print("{}: {}x{}".format(args.png, w, h))
    boxes = {}
    for text in args.box or ["전체=0,0,{},{}".format(w, h)]:
        name, value = parse_named(text, "box")
        try:
            x, y, bw, bh = (int(v) for v in value.split(","))
        except ValueError:
            raise SystemExit("형식 오류: {} (이름=x,y,너비,높이)".format(text))
        if x < 0 or y < 0 or bw < 1 or bh < 1 or x + bw > w or y + bh > h:
            raise SystemExit("화면 밖의 영역: {}".format(text))
        boxes[name] = (x, y, bw, bh)
    print("| 영역 | 상자 | 평균 밝기 | 밝기 10% | 중앙값 | 90% | 평균 채도 |")
    print("|---|---|---|---|---|---|---|")
    means = []
    for name, (x, y, bw, bh) in boxes.items():
        lum, sat = [], 0.0
        for yy in range(y, y + bh):
            for xx in range(x, x + bw):
                c = rgb(rows[yy], xx, ch)
                lum.append(luma(c))
                top = max(c)
                sat += (top - min(c)) / top if top else 0.0
        lum.sort()
        mean = sum(lum) / len(lum)
        means.append((name, mean))
        print("| {} | {},{},{},{} | {:.1f} | {:.0f} | {:.0f} | {:.0f} | {:.2f} |".format(
            name, x, y, bw, bh, mean, percentile(lum, 0.1), percentile(lum, 0.5), percentile(lum, 0.9), sat / len(lum)))
    for name, mean in means[1:]:
        print("평균 밝기 차이 {} - {} = {:+.1f}".format(means[0][0], name, means[0][1] - mean))
    if args.gray:
        write_png(args.gray, w, h, 1, [bytearray(int(luma(rgb(r, x, ch)) + 0.5) for x in range(w)) for r in rows])
        print("흑백: {}".format(args.gray))
    for text in args.crop:
        name, path = parse_named(text, "crop")
        if name not in boxes:
            raise SystemExit("--box에 없는 영역: {}".format(name))
        x, y, bw, bh = boxes[name]
        s, out = max(1, args.scale), []
        for yy in range(y, y + bh):
            line = bytearray()
            for xx in range(x, x + bw):
                line += bytes(rgb(rows[yy], xx, ch)) * s
            out += [line] * s
        write_png(path, bw * s, bh * s, 3, out)
        print("확대: {} ({}배)".format(path, s))
    return 0


if __name__ == "__main__":
    sys.exit(main())
