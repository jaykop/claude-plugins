"""소리 후보를 사용자가 듣고 선택하는 HTML 페이지 생성.

사용법:
  python listen_page.py <목록.json> --out <페이지.html>

목록.json 형식. 파일 경로는 목록.json이 있는 폴더 기준:
  {
    "title": "약탈자 무기 소리 1차",
    "items": [
      {
        "id": "club_hit",
        "when": "약탈자가 곤봉으로 몸을 때린다",
        "ask": "나무와 몸이 부딪히는 소리로 들리는가",
        "now": "game/assets/audio/sfx/hit_blunt.wav",
        "loop": false,
        "candidates": [
          {"name": "A", "files": ["out/club_a_v1.wav", "out/club_a_v2.wav"], "note": "마르고 짧음"},
          {"name": "B", "files": ["out/club_b_v1.wav"], "note": "몸이 울리는 무게를 강조"}
        ]
      }
    ]
  }
  ask, now, loop, note는 생략 가능

페이지에 소리 파일이 포함되어 인터넷과 원본 파일 없이 열린다. 한 항목의 소리는 같은 음량으로 재생한다.
사용자는 후보마다 채택/수정/버림과 메모를 남기고, 결과를 복사해서 대화에 붙여 넣는다.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import sys
from pathlib import Path

from sound_check import loudness_max, read_audio, true_peak_db

SIZE_WARNING_MB = 60
MIME = {".wav": "audio/wav", ".ogg": "audio/ogg", ".mp3": "audio/mpeg", ".flac": "audio/flac",
        ".opus": "audio/ogg", ".m4a": "audio/mp4"}


def load_clip(path: Path) -> dict:
    if path.suffix.lower() not in MIME:
        raise ValueError(f"브라우저에서 재생할 수 없는 형식: {path.name}")
    x, rate = read_audio(path)
    if not x.any():
        raise ValueError(f"무음 파일: {path.name}")
    return {
        "file": path.name,
        "seconds": round(len(x) / rate, 2),
        "loudness": loudness_max(x, rate),
        "headroom": -1.0 - true_peak_db(x),
        "src": f"data:{MIME[path.suffix.lower()]};base64," + base64.b64encode(path.read_bytes()).decode("ascii"),
    }


def build_item(raw: dict, base: Path) -> dict:
    for key in ("id", "when", "candidates"):
        if not raw.get(key):
            raise ValueError(f"항목 {raw.get('id', '?')}에 {key} 값 없음")
    voices = []
    if raw.get("now"):
        voices.append({"name": "지금", "note": "현재 게임에서 나는 소리", "now": True,
                       "clips": [load_clip(base / raw["now"])]})
    for c in raw["candidates"]:
        voices.append({"name": c["name"], "note": c.get("note", ""), "now": False,
                       "clips": [load_clip(base / f) for f in c["files"]]})
    # 큰 소리가 더 좋게 들리는 것을 막기 위해 모든 소리가 피크 여유 안에서 도달할 수 있는 음량으로 통일
    clips = [clip for voice in voices for clip in voice["clips"]]
    target = min(clip["loudness"] + clip["headroom"] for clip in clips)
    for clip in clips:
        clip["gain"] = round(10 ** ((target - clip.pop("loudness")) / 20), 4)
        del clip["headroom"]
    return {"id": raw["id"], "when": raw["when"], "ask": raw.get("ask", ""),
            "loop": bool(raw.get("loop")), "voices": voices}


PAGE = """<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>소리 고르기</title>
<style>
:root{color-scheme:light dark;--bg:#f6f5f2;--card:#fff;--line:#d8d5cd;--text:#22211e;--sub:#66625a;--on:#2f5d8a;--ontext:#fff}
@media(prefers-color-scheme:dark){:root{--bg:#1a1a1c;--card:#252528;--line:#3c3c41;--text:#ecebe7;--sub:#a5a29b;--on:#7fb0dd;--ontext:#111}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.55 "Pretendard","Malgun Gothic",system-ui,sans-serif}
main{max-width:860px;margin:0 auto;padding:28px 20px 120px}
h1{font-size:24px;margin:0 0 6px}h2{font-size:19px;margin:0}
p{margin:4px 0}.sub{color:var(--sub);font-size:14px}
section{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px;margin-top:18px}
.voice{border-top:1px solid var(--line);margin-top:14px;padding-top:14px}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.name{font-weight:700;min-width:44px}
button{font:inherit;min-height:40px;padding:6px 14px;border:1px solid var(--line);border-radius:8px;background:transparent;color:inherit;cursor:pointer}
button:hover{border-color:var(--on)}button:focus-visible,textarea:focus-visible{outline:2px solid var(--on);outline-offset:2px}
button[aria-pressed=true],button.playing{background:var(--on);border-color:var(--on);color:var(--ontext)}
.row+.row{margin-top:8px}
textarea{width:100%;margin-top:8px;padding:8px;font:inherit;border:1px solid var(--line);border-radius:8px;background:transparent;color:inherit;resize:vertical}
footer{position:fixed;inset:auto 0 0 0;background:var(--card);border-top:1px solid var(--line);padding:12px 20px}
footer .row{max-width:860px;margin:0 auto}
</style></head><body><main>
<h1 id="title"></h1>
<p class="sub">이 소리를 만든 쪽은 직접 듣지 못했습니다. 한 상황의 소리는 모두 같은 음량으로 재생합니다. 게임 안의 음량과는 다릅니다.</p>
<div id="items"></div></main>
<footer><div class="row"><button id="stop">정지</button><button id="copy">결과 복사</button><span id="status" class="sub" role="status">소리를 준비하는 중</span></div></footer>
<script id="data" type="application/json">__DATA__</script>
<script>
const data=JSON.parse(document.getElementById('data').textContent);
const key='game-sound:'+data.title+':'+data.stamp;
let saved={};try{saved=JSON.parse(localStorage.getItem(key))||{}}catch(e){}
const ctx=new AudioContext(),live=new Set();let timers=[];
const $=(tag,text,cls)=>{const e=document.createElement(tag);if(text)e.textContent=text;if(cls)e.className=cls;return e};
const status=t=>document.getElementById('status').textContent=t;
const save=()=>{try{localStorage.setItem(key,JSON.stringify(saved))}catch(e){}};
function stop(){timers.forEach(clearTimeout);timers=[];live.forEach(s=>{try{s.stop()}catch(e){}});live.clear();document.querySelectorAll('.playing').forEach(b=>b.classList.remove('playing'))}
function start(clip,loop,button){if(!clip.buffer)return;const s=ctx.createBufferSource(),g=ctx.createGain();s.buffer=clip.buffer;s.loop=loop;g.gain.value=clip.gain;s.connect(g).connect(ctx.destination);live.add(s);if(button)button.classList.add('playing');s.onended=()=>{live.delete(s);if(button)button.classList.remove('playing')};s.start()}
async function play(clip,loop,button){stop();await ctx.resume();start(clip,loop,button)}
async function repeat(clips){stop();await ctx.resume();let last=-1;for(let i=0;i<6;i++){let n=Math.floor(Math.random()*clips.length);if(clips.length>1&&n===last)n=(n+1)%clips.length;last=n;const c=clips[n];timers.push(setTimeout(()=>start(c,false),i*Math.max(350,Math.min(900,c.seconds*700))))}}
document.getElementById('title').textContent=data.title;document.title=data.title;
for(const item of data.items){
  const box=$('section');box.append($('h2',item.when));
  if(item.ask)box.append($('p','들으면서 확인할 것: '+item.ask,'sub'));
  for(const v of item.voices){
    const id=item.id+'/'+v.name,state=saved[id]=saved[id]||{verdict:'',memo:''};
    const div=$('div','','voice'),row=$('div','','row');row.append($('span',v.name,'name'));
    v.clips.forEach((c,i)=>{const b=$('button',v.clips.length>1?'▶ '+(i+1):'▶ 듣기');b.title=c.file+', '+c.seconds+'초';b.onclick=()=>play(c,item.loop,b);row.append(b)});
    if(!item.loop){const b=$('button','연속 6번');b.onclick=()=>repeat(v.clips);row.append(b)}
    div.append(row);if(v.note)div.append($('p',v.note,'sub'));
    if(!v.now){
      const pick=$('div','','row'),bs=[];
      for(const t of ['채택','수정','버림']){const b=$('button',t);b.setAttribute('aria-pressed',state.verdict===t);b.onclick=()=>{state.verdict=state.verdict===t?'':t;bs.forEach(x=>x.setAttribute('aria-pressed',x.textContent===state.verdict));save()};bs.push(b);pick.append(b)}
      const memo=$('textarea');memo.rows=1;memo.placeholder='메모 (예: 더 짧게, 나무 소리가 약함)';memo.setAttribute('aria-label',v.name+' 메모');memo.value=state.memo;memo.oninput=()=>{state.memo=memo.value;save()};
      div.append(pick,memo)
    }
    box.append(div)
  }
  document.getElementById('items').append(box)
}
document.getElementById('stop').onclick=stop;
document.addEventListener('keydown',e=>{if(e.key==='Escape')stop()});
document.getElementById('copy').onclick=async()=>{
  const lines=[data.title];
  for(const item of data.items){lines.push('- '+item.id+' ('+item.when+')');for(const v of item.voices)if(!v.now){const s=saved[item.id+'/'+v.name];lines.push('  - '+v.name+': '+(s.verdict||'미정')+(s.memo?' / '+s.memo.replace(/\\s+/g,' '):''))}}
  const text=lines.join('\\n');
  try{await navigator.clipboard.writeText(text);status('복사했습니다. 대화에 붙여 넣으세요.')}
  catch(e){const t=$('textarea');t.value=text;document.querySelector('main').append(t);t.rows=lines.length;t.select();status('복사하지 못했습니다. 아래 글을 직접 복사하세요.')}
};
(async()=>{let bad=0,n=0;for(const item of data.items)for(const v of item.voices)for(const c of v.clips){n++;try{c.buffer=await ctx.decodeAudioData(Uint8Array.from(atob(c.src.split(',')[1]),x=>x.charCodeAt(0)).buffer)}catch(e){bad++}delete c.src}
status(bad?'소리 '+n+'개 중 '+bad+'개를 재생할 수 없습니다.':'소리 '+n+'개 준비됨')})();
</script></body></html>
"""


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="소리 후보를 듣고 선택하는 HTML 페이지 생성")
    parser.add_argument("spec", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    try:
        spec = json.loads(args.spec.read_text(encoding="utf-8-sig"))
        items = [build_item(raw, args.spec.resolve().parent) for raw in spec["items"]]
    except (OSError, KeyError, ValueError, RuntimeError) as error:
        print(f"{type(error).__name__}: {error}", file=sys.stderr)
        return 2
    # 소리가 변경되면 이전 판정을 사용하지 않도록 내용의 해시로 저장 위치 구분
    stamp = hashlib.sha256(json.dumps(items, sort_keys=True).encode()).hexdigest()[:12]
    data = {"title": spec.get("title") or "소리 고르기", "stamp": stamp, "items": items}
    # 닫는 script 태그와 주석이 데이터 안에서 해석되지 않게 처리
    text = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(PAGE.replace("__DATA__", text), encoding="utf-8", newline="\n")

    size = args.out.stat().st_size / 1e6
    clips = sum(len(v["clips"]) for item in items for v in item["voices"])
    print(f"{args.out}  상황 {len(items)}개, 소리 {clips}개, {size:.1f}MB")
    if size > SIZE_WARNING_MB:
        print(f"NOTE 페이지가 {SIZE_WARNING_MB}MB를 넘음. 긴 음악은 OGG로 변환 후 추가")
    return 0


if __name__ == "__main__":
    sys.exit(main())
