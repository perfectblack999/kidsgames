"""Voice clips for Longer or Shorter. Usage: python3 tools/measure_clips.py MODEL_DIR
Prompts and answers come from the ASK and RIGHT lists in longer-shorter/index.html."""
import sys, re, json, os, shutil
sys.path.insert(0, os.path.dirname(__file__)); import voice
md = sys.argv[1]; root = os.path.join(os.path.dirname(__file__), '..', 'longer-shorter')
html = open(f'{root}/index.html', encoding='utf-8').read()
obj = lambda name: json.loads(re.sub(r'(\w+):', r'"\1":', re.search(rf'const {name}=(\{{.*?\}});', html).group(1)).replace("'", '"'))
ASK, RIGHT = obj('ASK'), obj('RIGHT')
P = lambda t: voice.ph(md, t)
N = .9
W = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven']
J = [(k, P(t), N) for k, t in ASK.items()] + [(f'r_{k}', P(t), N) for k, t in RIGHT.items()]
for i, t in enumerate(['Yes!', 'Great job!', 'You got it!', 'Super!', 'Nice measuring!']): J.append((f'praise{i}', P(t), N))
J += [(f'n{n}', P(W[n].capitalize() + '!'), N) for n in range(1, 8)]
J += [(f'm{n}', P(f'It is {W[n]} paper clips long!'), N) for n in range(2, 8)]
J += [('nope', P('Look again!'), N),
      ('ends', P('Look where each one ends.'), N),
      ('scale', P('The heavy side goes down.'), N),
      ('look', P('Look at the shiny one.'), N),
      ('measure', P('How many paper clips long is it? Tap to add a clip.'), N),
      ('count', P('Count the clips. How many?'), N),
      ('addmore', P('Tap each clip to count it.'), N),
      ('tower', P('You built your tower to the top!'), N)]
for k, t in [('cat', 'Kitty!'), ('husky', 'Pup!'), ('otter', 'Otter!'), ('fox', 'Fox!'), ('cheetah', 'Cheetah!')]: J.append((f'b_{k}', P(t), N))
out = f'{root}/audio'; shutil.rmtree(out, ignore_errors=True)
voice.render(md, out, J)
print(len(J), 'clips')
