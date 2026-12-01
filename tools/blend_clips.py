"""Voice clips for Blend Builders. Usage: python3 tools/blend_clips.py MODEL_DIR"""
import sys, re, ast, os, shutil
sys.path.insert(0, os.path.dirname(__file__)); import voice
md = sys.argv[1]; root = os.path.join(os.path.dirname(__file__), '..', 'blend-builders')
html = open(f'{root}/index.html').read()
L = {n: ast.literal_eval(re.search(rf'const {n}=(\[.*?\]);', html).group(1)) for n in ['L1', 'L2', 'L3']}
P = lambda t: voice.ph(md, t)
SND = {'sh':'ʃːː','ch':P('chuh'),'th':'θːː','wh':'wˈʌ','bl':'blˈʌ','cl':'klˈʌ','fl':'flˈʌ','gr':'ɡɹˈʌ','tr':'tɹˈʌ','st':'stˈʌ','sn':'snˈʌ','sw':'swˈʌ','dr':'dɹˈʌ','cr':'kɹˈʌ','pl':'plˈʌ','sp':'spˈʌ'}
NAMES = {'Amarachi': 'ɑmˈɑɹɑtʃi', 'Ikenna': 'ikˈɛnɑ'}
N, S = .9, .62
J = []
for b, w, _ in L['L2']:
    s, pw = SND[b], P(w)
    J += [(f'q_{b}', f"{P('Which letters make')}, {s}, {P('like in')} {pw}?", N),
          (f'slow_q_{b}', f"{s}. {s}. {P('like')} {pw}.", .7),
          (f'try_{b}', f"{P('Try again.')} {s}, {P('like')} {pw}.", N),
          (f'conf_{b}', f"{s}, {pw}!", N)]
for w in [x[0] for x in L['L1'] + L['L3']]:
    pw = P(w)
    J += [(f'q_{w}', f"{P('Which one says')}, {pw}?", N), (f'slow_{w}', f"{pw}. {pw}.", S),
          (f'try_{w}', f"{P('Try again.')} {pw}.", N), (f'w_{w}', f"{pw}!", N)]
for i, t in enumerate(['Yes!', 'You got it!', 'Great blending!', 'Super!', 'Nice listening!']): J.append((f'praise{i}', P(t), N))
TITLES = re.findall(r"(\w+):'(Pick [^']+)'", html)
for key, t in TITLES: J.append((f't_{key}', P(t + '!'), N))
for n, p in NAMES.items(): J += [(f'n_{n}', p + '!', N), (f'great_{n}', f"{P('Great blending,')} {p}!", N)]
J += [('built', P('You built it!'), N), ('shuffle', P('Shuffle!'), N)]
out = f'{root}/audio'; shutil.rmtree(out, ignore_errors=True)
voice.render(md, out, J)
print(len(J), 'clips')
