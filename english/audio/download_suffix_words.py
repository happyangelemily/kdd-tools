#!/usr/bin/env python3
import os, re, time, subprocess, urllib.request

AUDIO_DIR = "/mnt/e/儿童教育/英语/自然拼读/audio/words"
HEADERS = {"User-Agent": "Mozilla/5.0"}

words = [
'celebration','relation','population','creation','preparation','operation','conversation','pronunciation','translation','explanation','presentation','observation',
'exhibition','opposition','recognition','ambition','edition','nutrition','repetition','composition','expedition','acquisition','transition','proposition','petition','partition',
'devotion','notion','promotion','evolution','institution','contribution','distribution','execution','constitution','resolution','substitution','absolution','caution',
'injection','selection','reaction','correction','connection','production','protection','reflection','invention','election','introduction','instruction','destruction',
'confusion','conclusion','occasion','provision','persuasion','illusion','fusion','erosion',
'tension','mansion','pension','comprehension',
'structure','gesture','posture','texture','moisture','sculpture','lecture','departure','agriculture',
'composure','disclosure','displeasure',
'suggestion','digestion','equation','premature','overture','pressure','censure'
]

def download_oxford(word):
    out = os.path.join(AUDIO_DIR, f"{word}.mp3")
    url = f"https://www.oxfordlearnersdictionaries.com/definition/english/{word}"
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8")
    except Exception:
        return False
    m = re.search(r'data-src-mp3="([^"]*uk[^"]*\.mp3)"', html) or re.search(r'data-src-mp3="([^"]*\.mp3)"', html)
    if not m:
        return False
    try:
        data = urllib.request.urlopen(urllib.request.Request(m.group(1), headers=HEADERS), timeout=15).read()
        with open(out, "wb") as f:
            f.write(data)
        return os.path.getsize(out) > 1000
    except Exception:
        return False

def download_edge(word):
    out = os.path.join(AUDIO_DIR, f"{word}.mp3")
    tmp = f"/tmp/edgetts_{word}.mp3"
    try:
        subprocess.run(['edge-tts','--voice','en-GB-SoniaNeural','--text',word,'--write-media',tmp],
                       capture_output=True, timeout=25, check=True)
        subprocess.run(['ffmpeg','-y','-i',tmp,'-acodec','libmp3lame','-ar','44100','-ac','1','-ab','128k','-map_metadata','-1',out],
                       capture_output=True, timeout=15, check=True)
        os.remove(tmp)
        return os.path.exists(out) and os.path.getsize(out) > 500
    except Exception:
        return False

ok = 0
fail = []
for w in words:
    out = os.path.join(AUDIO_DIR, f"{w}.mp3")
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        ok += 1
        continue
    if download_oxford(w):
        print(f"OK [Oxford] {w}", flush=True); ok += 1
    elif download_edge(w):
        print(f"OK [edge-GB] {w}", flush=True); ok += 1
    else:
        print(f"FAIL {w}", flush=True); fail.append(w)
    time.sleep(0.3)

print(f"\nDONE {ok}/{len(words)}  fail={fail}", flush=True)
