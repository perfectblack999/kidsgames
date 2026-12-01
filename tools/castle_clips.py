"""Voice clips for Word Castle. Usage: python3 tools/castle_clips.py MODEL_DIR
Clip key = slug of the spoken text; letter names are ltr_<x>; letter sounds are snd_<text>; slow words are slow_<word>."""
import sys, re, ast, os, shutil
sys.path.insert(0, os.path.dirname(__file__)); import voice
md = sys.argv[1]; root = os.path.join(os.path.dirname(__file__), '..', 'word-castle')
h = open(f'{root}/index.html').read()
slug = lambda t: re.sub(r'^_+|_+$', '', re.sub(r'[^a-z0-9]+', '_', t.lower()))
P = lambda t: voice.ph(md, t)
words = set()
for w in re.findall(r"words:'(.*?)'\.split", h): words |= set(w.split())
for blk in ['PICS', 'BUILD']: words |= set(re.findall(r"\['([a-z]+)'", re.search(rf'const {blk}=\[(.*?)\];', h).group(1)))
SND = dict(re.findall(r"(\w+):'([^']*)'", re.search(r'const SND=\{(.*?)\};', h).group(1)))
PRAISE = ast.literal_eval(re.search(r'const PRAISE=(\[.*?\]);', h).group(1))
PICS = re.findall(r"\['([a-z]+)'", re.search(r'const PICS=\[(.*?)\];', h).group(1))
BUILD = re.findall(r"\['([a-z]+)'", re.search(r'const BUILD=\[(.*?)\];', h).group(1))
UNIT = {'a':'ˈæː','e':'ˈɛː','i':'ˈɪː','o':'ˈɑː','u':'ˈʌː','b':'bˈʌ','c':'kˈʌ','k':'kˈʌ','ck':'kˈʌ','d':'dˈʌ','f':'fːː','g':'ɡˈʌ','h':'hˈʌ','j':P('juh'),
        'l':'lːː','m':'mːː','n':'nːː','p':'pˈʌ','q':'kwˈʌ','r':'ɹːː','s':'sːː','t':'tˈʌ','v':'vːː','w':'wˈʌ','x':'ks','y':'jˈʌ','z':'zːː','sh':'ʃːː','ch':P('chuh'),'th':'θːː'}
NAMES = dict(zip('abcdefghijklmnopqrstuvwxyz', 'ay bee see dee ee eff gee aitch eye jay kay el em en oh pee cue are ess tee you vee double-you ex why zee'.split()))
N = .9
J = []
for w in sorted(words):
    J += [(slug(w), P(w) + '.', N), (f'slow_{slug(w)}', P(w) + '.', .55)]
for c, n in NAMES.items(): J.append((f'ltr_{c}', P(n.replace('-', ' ')) + '.', N))
done = set()
for u, t in SND.items():
    if t in done: continue
    done.add(t); J.append((f'snd_{slug(t)}', UNIT[u], N))
lines = ['Good try! Listen.', 'Your turn! Say it out loud, then tap the star.', 'Round complete! Luna is so proud of you.', 'You got a new sticker!'] + PRAISE
lines += [f"You made {'an' if w[0] in 'aeiou' else 'a'} {w}!" for w in PICS] + [f'Can you build {w}?' for w in BUILD]
for t in lines: J.append((slug(t), P(t), N))
out = f'{root}/audio'; shutil.rmtree(out, ignore_errors=True)
voice.render(md, out, J); print(len(J), 'clips')
