"""Voice clips for Dino Munch. Usage: python3 tools/dino_clips.py MODEL_DIR"""
import sys, re, json, os, shutil
sys.path.insert(0, os.path.dirname(__file__)); import voice
md = sys.argv[1]; root = os.path.join(os.path.dirname(__file__), '..', 'dino-munch')
html = open(f'{root}/index.html', encoding='utf-8').read()
W = sum((json.loads(re.search(rf'const {n}=(\[.*?\n\]);', html, re.S).group(1)) for n in ['W2', 'W3']), [])
P = lambda t: voice.ph(md, t)
NAMES = {'Amarachi': 'ɑmˈɑɹɑtʃi', 'Ikenna': 'ikˈɛnɑ'}
N = .9
J = []
for word, parts, sounds in W:
    pw = P(word)
    for i, s in enumerate(sounds):
        J.append((f's_{word}_{i}', s, .8))
    J += [(f'w_{word}', pw + '!', N),
          (f'b_{word}', '. '.join(sounds) + '. ' + pw + '!', .75)]
for i, t in enumerate(['Yes!', 'Great job!', 'You read it!', 'Super!', 'Nice reading!']): J.append((f'praise{i}', P(t), N))
J += [('read', P('Read each part of the word. Say it out loud!'), N),
      ('try', P('Try again. Tap the part to hear it.'), N),
      ('yum', P('Yum yum!'), N),
      ('full', P('Your dino is full! You win!'), N)]
for k, t in [('rex', 'T. rex!'), ('stego', 'Stegosaurus!'), ('trike', 'Triceratops!'), ('bronto', 'Brontosaurus!')]: J.append((f'd_{k}', P(t), N))
for c in ['green', 'orange', 'blue', 'purple', 'pink', 'yellow']: J.append((f'c_{c}', P(c.capitalize() + '!'), N))
for n, p in NAMES.items(): J += [(f'n_{n}', p + '!', N), (f'great_{n}', f"{P('Great reading,')} {p}!", N)]
out = f'{root}/audio'; shutil.rmtree(out, ignore_errors=True)
voice.render(md, out, J)
print(len(J), 'clips')
