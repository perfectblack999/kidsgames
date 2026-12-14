"""Voice clips for Story Steps. Usage: python3 tools/story_clips.py MODEL_DIR
Reads the STORIES list from story-steps/index.html, so adding a story there and rerunning this records it.
Story lines are read a little slower than the prompts so a 4 or 5 year old can follow."""
import sys, re, json, os, shutil
sys.path.insert(0, os.path.dirname(__file__)); import voice
md = sys.argv[1]; root = os.path.join(os.path.dirname(__file__), '..', 'story-steps')
html = open(f'{root}/index.html', encoding='utf-8').read()
STORIES = json.loads(re.search(r'const STORIES=(\[.*?\n\]);', html, re.S).group(1))
P = lambda t: voice.ph(md, t)
N, SLOW = .9, .82
J = []
for s in STORIES:
    J.append((f"t_{s['id']}", P(s['title'] + '.'), N))
    J += [(f"s_{s['id']}_{i}", P(t), SLOW) for i, (_, t) in enumerate(s['steps'])]
    J.append((f"q_{s['id']}", P(s['q']), N))
    J += [(f"a_{s['id']}_{i}", P(t + '?'), N) for i, (_, t) in enumerate(s['a'])]
for i, t in enumerate(['Yes!', 'Great job!', 'You got it!', 'Super!', 'Nice listening!']): J.append((f'praise{i}', P(t), N))
J += [('listen', P('Listen to the story.'), N),
      ('ready', P('Now put the pictures in order.'), N),
      ('first', P('What happened first?'), N),
      ('next', P('What happened next?'), N),
      ('last', P('What happened last?'), N),
      ('nope', P('Not that one. Try again!'), N),
      ('look', P('Look for the shiny picture.'), N),
      ('qno', P('Not quite. Try another one.'), N),
      ('newbook', P('You got a new book!'), N),
      ('done', P('You read three stories! Great reading!'), N)]
for k, t in [('cat', 'Kitty!'), ('husky', 'Pup!'), ('otter', 'Otter!'), ('fox', 'Fox!'), ('cheetah', 'Cheetah!')]: J.append((f'b_{k}', P(t), N))
out = f'{root}/audio'; shutil.rmtree(out, ignore_errors=True)
voice.render(md, out, J)
print(len(J), 'clips')
