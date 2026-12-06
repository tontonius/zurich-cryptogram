"""New untested baseline, not a recovered historical script."""
import argparse, collections, math, random, string
from pathlib import Path
p = argparse.ArgumentParser()
p.add_argument("ciphertext")
p.add_argument("quadgrams")
p.add_argument("--alphabet", default=string.ascii_uppercase)
p.add_argument("--restarts", type=int, default=30)
p.add_argument("--steps", type=int, default=20000)
p.add_argument("--seed", type=int, default=42)
p.add_argument("--reverse", action="store_true")
a = p.parse_args()
rng = random.Random(a.seed)
raw = Path(a.ciphertext).read_text().upper()
if a.reverse: raw = raw[::-1]
symbols = sorted(set(raw) & set(string.ascii_uppercase))
alphabet = list(dict.fromkeys(a.alphabet))
assert len(alphabet) >= len(symbols)
counts = collections.Counter()
for line in Path(a.quadgrams).read_text(encoding="utf-8-sig").splitlines():
    f = line.split()
    if len(f) == 2 and len(f[0]) == 4:
        try: counts[f[0].upper()] += int(f[1])
        except ValueError: pass
total = sum(counts.values())
assert total > 0
floor = math.log(.1/total)
logp = {g:math.log(n/total) for g,n in counts.items() if n>0}
idx = {c:i for i,c in enumerate(symbols)}
s = [idx[c] for c in raw if c in idx]
windows = collections.Counter(zip(s,s[1:],s[2:],s[3:]))
def score(k):
    return sum(n*logp.get(k[i]+k[j]+k[l]+k[m],floor) for (i,j,l,m),n in windows.items())
best = -math.inf
for restart in range(a.restarts):
    k = rng.sample(alphabet,len(alphabet))
    v = score(k)
    for step in range(a.steps):
        i,j = rng.sample(range(len(k)),2)
        k[i],k[j] = k[j],k[i]
        candidate = score(k)
        t = 15*(.08/15)**(step/max(1,a.steps-1))
        if candidate >= v or rng.random() < math.exp((candidate-v)/t):
            v = candidate
        else: k[i],k[j] = k[j],k[i]
        if v > best:
            best = v
            key = dict(zip(symbols,k))
    print(restart+1,best,flush=True)
print(key)
print("".join(key.get(c,c) for c in raw))
