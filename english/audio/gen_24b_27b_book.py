#!/usr/bin/env python3
"""重新生成 24b + 27b 绘本旁白（4 页故事，44.1kHz 单声道）。"""
import subprocess, os

books = {
    '24b': [
        "I receive a key. It is a shiny key. What can it open?",
        "I see a big machine. It sits under the ceiling. The key fits!",
        "The key turns. Out comes a hot pizza! What a treat!",
        "I am so glad. I share the pizza. What a good day!",
    ],
    '27b': [
        "We visit a museum. It is so big. What a beautiful place!",
        "We see beautiful art. Every room is a beauty. Wow! we say.",
        "A little bug is a nuisance. It flies around us. We shoo it away.",
        "We are so glad. The museum was beautiful. What a good day!",
    ],
}

voices = {'uk': 'en-GB-SoniaNeural', 'us': 'en-US-JennyNeural'}
outdir = '/mnt/e/儿童教育/英语/自然拼读/audio/book'

n = 0
for book, pages in books.items():
    for i, text in enumerate(pages, 1):
        for accent, voice in voices.items():
            tmp = f'/tmp/{book}_p{i}_{accent}.mp3'
            out = f'{outdir}/{book}-page{i}-{accent}.mp3'
            subprocess.run(['edge-tts', '--voice', voice, '--text', text, '--write-media', tmp], check=True, capture_output=True)
            subprocess.run(['ffmpeg', '-y', '-i', tmp, '-acodec', 'libmp3lame', '-ar', '44100', '-ac', '1', '-ab', '128k', '-map_metadata', '-1', out], check=True, capture_output=True)
            os.remove(tmp); n += 1
            print(f'OK {book}-page{i}-{accent}.mp3', flush=True)

# 删除旧 page5
for book in books:
    for accent in ('uk', 'us'):
        p = f'{outdir}/{book}-page5-{accent}.mp3'
        if os.path.exists(p):
            os.remove(p); print(f'DEL {book}-page5-{accent}.mp3')

print(f'DONE {n} files')
