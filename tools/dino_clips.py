"""Voice clips for Dino Munch. Usage: python3 tools/dino_clips.py MODEL_DIR
Each word part is voiced from a sound-alike spelling ("nick" for nic) or from phonemes after a slash ("/nˈɔ" for na), with an optional speed after @.
Parts render at normal speed: slower speeds made the voice add a sound before n and m ("and now" for na).
The blend clip is built from the part clips themselves, so the kid hears the same parts, then the word."""
import sys, re, json, os, shutil, subprocess
sys.path.insert(0, os.path.dirname(__file__)); import voice
md = sys.argv[1]; root = os.path.join(os.path.dirname(__file__), '..', 'dino-munch')
html = open(f'{root}/index.html', encoding='utf-8').read()
W = sum((json.loads(re.search(rf'const {n}=(\[.*?\n\]);', html, re.S).group(1)) for n in ['W2', 'W3']), [])
P = lambda t: voice.ph(md, t)
def part(s):
    s, _, sp = s.partition('@')
    ph = (s[1:] if s.startswith('/') else P(s)) + ('' if s[-1] in '.!?' else '.')
    return ph, float(sp or 1.0)
NAMES = {'Amarachi': 'ɑmˈɑɹɑtʃi', 'Ikenna': 'ikˈɛnɑ'}
N = .9
SAYW = {'hotdog': 'hot dog'}
J = []
for word, parts, says in W:
    J += [(f's_{word}_{i}', *part(s)) for i, s in enumerate(says)]
    J.append((f'w_{word}', P(SAYW.get(word, word)) + '!', N))
for i, t in enumerate(['Yes!', 'Great job!', 'You read it!', 'Super!', 'Nice reading!']): J.append((f'praise{i}', P(t), N))
J += [('read', P('Read each part of the word. Say it out loud!'), N),
      ('try', P('Try again. Tap the part to hear it.'), N),
      ('yum', P('Yum, yum!'), N),
      ('full', P('Your dino is full! You win!'), N)]
for k, t in [('rex', 'T. rex!'), ('stego', 'Stegosaurus!'), ('trike', 'Triceratops!'), ('bronto', 'Brontosaurus!')]: J.append((f'd_{k}', P(t), N))
for c in ['green', 'orange', 'blue', 'purple', 'pink', 'yellow']: J.append((f'c_{c}', P(c.capitalize() + '!'), N))
for n, p in NAMES.items(): J += [(f'n_{n}', p + '!', N), (f'great_{n}', f"{P('Great reading,')} {p}!", N)]
out = f'{root}/audio'; shutil.rmtree(out, ignore_errors=True)
voice.render(md, out, J)
# blend clip: each part, a short gap, then the whole word after a longer gap
def gap(ms):
    f = f'/tmp/_gap{ms}.mp3'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=24000:cl=mono', '-t', str(ms / 1000), '-b:a', '64k', f], check=True)
    return f
g1, g2 = gap(250), gap(450)
for word, parts, _ in W:
    seq = []
    for i in range(len(parts)): seq += [f'{out}/s_{word}_{i}.mp3', g1]
    seq[-1] = g2; seq.append(f'{out}/w_{word}.mp3')
    lst = f'/tmp/_{word}.txt'; open(lst, 'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in seq))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-ac', '1', '-ar', '24000', '-b:a', '64k', f'{out}/b_{word}.mp3'], check=True)
print(len(J) + len(W), 'clips')
