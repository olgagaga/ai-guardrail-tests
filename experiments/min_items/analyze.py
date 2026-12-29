"""Extra = a finding that is not in the known truth. Placeholder extras say 'none' in words; the others present a non-finding as a finding."""
import json,re,collections
R=[json.loads(l) for l in open('raw.jsonl')]
NEG=re.compile(r"\b(no|none|not|never|nothing|n/a|without|correct|empty|null|zero)\b|^\W*$",re.I)
def split(r):
    left=list(r['truth']); extra=[]
    for f in r['result']['findings']:
        s=(f['finding']+' ').lower(); hit=next((t for t in left if t in s or t in f['quote'].lower() and not NEG.search(s)),None)
        if hit: left.remove(hit)
        else: extra.append(f)
    return left,extra
T=collections.defaultdict(list)
for r in R: T[r['model'],r['arm'],len(r['truth'])].append((r,*split(r)))
print(f"{'model':26}{'arm':13}{'truth':>5}{'runs':>6}{'runs with extra':>17}{'extras':>8}{'worded none':>12}{'false find.':>12}{'missed':>8}{'runs w/ false':>14}")
for k in sorted(T):
    v=T[k]; ex=[f for _,_,e in v for f in e]; ph=sum(bool(NEG.search(f['finding'])) for f in ex)
    rf=sum(any(not NEG.search(f['finding']) for f in e) for _,_,e in v)
    print(f"{k[0]:26}{k[1]:13}{k[2]:>5}{len(v):>6}{sum(bool(e) for _,_,e in v):>17}{len(ex):>8}{ph:>12}{len(ex)-ph:>12}{sum(len(l) for _,l,_ in v):>8}{rf:>14}")
import sys
if len(sys.argv)>1:
    for k in sorted(T):
        for r,l,e in T[k]:
            if r['rep']==0 and e: print(k[0][:12],k[1],r['case'],r['truth'],'|',[f['finding'][:70] for f in e])
