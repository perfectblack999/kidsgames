"""Voice clips for Road Trip Math. Usage: python3 tools/road_clips.py MODEL_DIR
Every clip is a key in the game's SAY table: the word-problem stories (q_*), answers (a_*), number words and prompts."""
import sys, re, json, os, shutil
sys.path.insert(0, os.path.dirname(__file__)); import voice
md = sys.argv[1]; root = os.path.join(os.path.dirname(__file__), '..', 'road-trip')
html = open(f'{root}/index.html', encoding='utf-8').read()
SAY = json.loads(re.search(r'const SAY=(\{.*?\});\n', html).group(1))
P = lambda t: voice.ph(md, t)
J = [(k, P(t), .85 if k.startswith('q_') else .9) for k, t in SAY.items()]
out = f'{root}/audio'; shutil.rmtree(out, ignore_errors=True)
voice.render(md, out, J)
print(len(J), 'clips')
