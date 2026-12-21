"""Voice clips for Backtrack. Usage: python3 tools/backtrack_clips.py MODEL_DIR
Every line comes from the word tables in backtrack/index.html, so adding a room, toy or story there and rerunning this records it.
Questions and stories are read a little slower than the rest."""
import sys, re, json, os, shutil
sys.path.insert(0, os.path.dirname(__file__)); import voice
md = sys.argv[1]; root = os.path.join(os.path.dirname(__file__), '..', 'backtrack')
html = open(f'{root}/index.html', encoding='utf-8').read()
T = lambda n: json.loads(re.search(rf'^const {n}=(\{{.*?\}}|\[.*?\n\]);$', html, re.S | re.M).group(1))
SAY = T('SAY')
for t, line in T('ROOMSAY').items():
    for k, name in T('ROOMS').items(): SAY[f'{t}_{k}'] = line.replace('{}', name)
for t, line in T('TOYSAY').items():
    for k, name in T('TOYS').items(): SAY[f'{t}_{k}'] = line.replace('{}', name)
SLOW = {k for k in SAY if k.split('_')[0] in ('d', 'b', 'had', 'not')} | {'because', 'where'}
for s in T('STORIES'):
    for i, step in enumerate(s['steps']): SAY[f"{s['id']}_{i}"] = step[2]; SLOW.add(f"{s['id']}_{i}")
J = [(k, voice.ph(md, t), .85 if k in SLOW else .9) for k, t in SAY.items()]
out = f'{root}/audio'; shutil.rmtree(out, ignore_errors=True)
voice.render(md, out, J)
print(len(J), 'clips')
