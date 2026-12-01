"""Generate Blend Builders voice clips with Kokoro (af_heart).
Usage: python3 make_audio.py MODEL_DIR OUT_DIR  -> writes mp3s and clips.json (text -> file)."""
import sys, json, re, subprocess, soundfile as sf, numpy as np
from kokoro_onnx import Kokoro
md, out = sys.argv[1], sys.argv[2]
k = Kokoro(f'{md}/kokoro-v1.0.onnx', f'{md}/voices-v1.0.bin')
V, SP = 'af_heart', 0.88
NAMES = {'Amarachi': 'ɑmˈɑɹɑtʃi', 'Ikenna': 'ikˈɛnɑ'}
SOUNDS = {'shh':'ʃːː','chuh':'tʃˈʌ','thuh':'θːː','wuh':'wˈʌ','bluh':'blˈʌ','cluh':'klˈʌ','fluh':'flˈʌ','gruh':'ɡɹˈʌ','truh':'tɹˈʌ','stuh':'stˈʌ','snuh':'snˈʌ','swuh':'swˈʌ','druh':'dɹˈʌ','cruh':'kɹˈʌ','pluh':'plˈʌ','spuh':'spˈʌ'}
WORDS = 'cat dog sun pig bed hat cup fox bus map net jam hen bug ship chip thumb whale blue clap flag green tree star snake swim drum crab plum spoon frog stop plant snack grin truck sled'.split()
LINES = ['Which letters make','like in','Which one says','Try again.','like','You built it!','Shuffle!',
 'Yes!','You got it!','Great blending!','Super!','Nice listening!',
 'Pick a color!','Pick the wheels!','Pick the windows!','Pick the lights!','Pick a design!','Pick the back!','Pick the boost!','Pick the top!',
 'Pick her hair!','Pick her top!','Pick a skirt or pants!','Pick her shoes!','Pick something for her hair!','Pick her jewelry!','Pick something to hold!','Pick a finishing touch!']
def ph(t): return k.tokenizer.phonemize(t, 'en-us')
jobs = [(t, ph(t)) for t in LINES + WORDS]
jobs += [(s, p) for s, p in SOUNDS.items()]
for n, p in NAMES.items():
    jobs += [(n, p), (f'Great blending, {n}!', ph('Great blending,') + ' ' + p + '!')]
m = {}
for text, phon in jobs:
    slug = re.sub(r'[^a-z0-9]+', '_', text.lower()).strip('_')
    a, sr = k.create(phon, voice=V, speed=SP, is_phonemes=True)
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz): a = a[max(0, nz[0]-1200): nz[-1]+2400]
    sf.write('/tmp/clip.wav', a, sr)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/clip.wav','-ac','1','-ar','24000','-b:a','64k',f'{out}/{slug}.mp3'], check=True)
    m[text] = slug; print(f'{slug:32s} {len(a)/sr:.2f}s')
json.dump(m, open(f'{out}/clips.json','w'), indent=0)
