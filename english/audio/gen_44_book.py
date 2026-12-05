#!/usr/bin/env python3
"""Generate 44b (schwi) book narration via edge-tts, 44.1kHz mono. 8 pages."""
import subprocess, os

pages = [
    "A happy baby lives in the city. She smiles all day. She wants to see a funny movie.",
    "She has a lucky monkey. It is very pretty. She loves it so much.",
    "They go to see the movie. The baby holds her monkey. She eats a cookie.",
    "Oh no! The monkey is not there! The baby is angry. Where did it go? she cries.",
    "They must decide what to do. Look in every pocket! says mom. They visit the market.",
    "A boy has a rocket. But it is not her monkey. The baby is still angry. Keep looking! says mom.",
    "At last! The monkey is under a blanket on the carpet. Here it is! The baby is so happy.",
    "They return home. The baby hugs her lucky monkey. What a happy city day!",
]

voices = {'uk': 'en-GB-SoniaNeural', 'us': 'en-US-JennyNeural'}
outdir = '/mnt/e/儿童教育/英语/自然拼读/audio/book'

for i, text in enumerate(pages, 1):
    for accent, voice in voices.items():
        tmp = f'/tmp/44_page{i}_{accent}.mp3'
        out = f'{outdir}/44-page{i}-{accent}.mp3'
        subprocess.run(['edge-tts', '--voice', voice, '--text', text, '--write-media', tmp],
                       check=True, capture_output=True)
        subprocess.run(['ffmpeg', '-y', '-i', tmp, '-acodec', 'libmp3lame', '-ar', '44100',
                        '-ac', '1', '-ab', '128k', '-map_metadata', '-1', out],
                       check=True, capture_output=True)
        os.remove(tmp)
        print(f'OK 44-page{i}-{accent}.mp3 ({os.path.getsize(out)} bytes)')

print('DONE 16 files')
