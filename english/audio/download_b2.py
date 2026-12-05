#!/usr/bin/env python3
import os, re, subprocess, urllib.request

words_dir = "/mnt/e/儿童教育/英语/自然拼读/audio/words"
HEADERS = {"User-Agent": "Mozilla/5.0"}

words = "precious religious spontaneous specific suspicious policy tendency pharmacy taxes quizzes speeches prizes sizes roses puppies ponies selves zeros volcanoes torpedoes reaches relaxes searches supplies satisfies tidies outdoes undoes study worry unwell unpaid unseen unusual restart reprint recount reenter pregame prewar preteen preorder prewash preboard prebook precheck preload prequalify weekly suddenly wonderful powerful peaceful playful thoughtful truthful warmest oldest youngest salty sandy rocky wealthy".split()

def download_oxford(word):
    out = os.path.join(words_dir, f"{word}.mp3")
    try:
        html = urllib.request.urlopen(urllib.request.Request(f"https://www.oxfordlearnersdictionaries.com/definition/english/{word}", headers=HEADERS), timeout=12).read().decode("utf-8")
    except Exception:
        return False
    m = re.search(r'data-src-mp3="([^"]*uk[^"]*\.mp3)"', html) or re.search(r'data-src-mp3="([^"]*\.mp3)"', html)
    if not m: return False
    try:
        open(out,"wb").write(urllib.request.urlopen(urllib.request.Request(m.group(1), headers=HEADERS), timeout=12).read())
        return os.path.getsize(out) > 1000
    except Exception:
        return False

def download_edge(word):
    out = os.path.join(words_dir, f"{word}.mp3"); tmp = f"/tmp/et_{word}.mp3"
    try:
        subprocess.run(['edge-tts','--voice','en-GB-SoniaNeural','--text',word,'--write-media',tmp], capture_output=True, timeout=25, check=True)
        subprocess.run(['ffmpeg','-y','-i',tmp,'-acodec','libmp3lame','-ar','44100','-ac','1','-ab','128k','-map_metadata','-1',out], capture_output=True, timeout=15, check=True)
        os.remove(tmp)
        return os.path.exists(out) and os.path.getsize(out) > 500
    except Exception:
        return False

ok = 0; fail = []
for w in words:
    p = os.path.join(words_dir, f"{w}.mp3")
    if os.path.exists(p) and os.path.getsize(p) > 1000:
        ok += 1; continue
    if download_oxford(w) or download_edge(w):
        ok += 1
    else:
        fail.append(w)
print(f"DONE {ok}/{len(words)} fail={fail}", flush=True)
