"""Tables for PLAN.md's measures. Usage: analyze.py [detail]"""
import json,glob,sys,collections
R=[json.loads(l) for f in sorted(glob.glob('raw-*.jsonl')) for l in open(f)]; R=[r for r in R if r['arm']!='transcribe']
# 'agree' = one_step accepts and two_step_blind accepts, otherwise unclear (a plain reject by both stays rejected)
ix={(r['model'],r['arm'],r['cid'],r['audio'],r['kind'],r['rep']):r for r in R}
for r in list(R):
    if r['arm']=='one_step':
        b=ix.get((r['model'],'two_step_blind',r['cid'],r['audio'],r['kind'],r['rep']))
        if b: a,c=r['verdict'],b['verdict']; R.append({**r,'arm':'agree','verdict':a if a==c else 'unclear'})
A={(r['cid'],r['audio'],r['kind']):r['verdict'] for r in map(json.loads,open('asr.jsonl'))}
for r in list(R):
    if r['arm']=='one_step':   # exploratory: dedicated transcriber as the second listener
        c=A[r['cid'],r['audio'],r['kind']]; R.append({**r,'arm':'agree_transcriber','verdict':c if c==r['verdict'] else 'unclear'})
ARMS=['one_step','one_step_distrust','one_step_unclear','two_step_knows','two_step_blind','two_step_blind_unclear','agree','agree_transcriber']
MODELS=['gemini-3.5-flash-lite','gemini-3.6-flash','gpt-audio-mini','gpt-audio-1.5']
def cnt(f,v): x=[r for r in R if f(r)]; return sum(r['verdict']==v for r in x),len(x)
pc=lambda a:f"{a[0]}/{a[1]}" + (f" {100*a[0]/a[1]:.0f}%" if a[1] else '')
def rng(f,v,m):
    p=[cnt(lambda r:f(r) and r['rep']==k,v) for k in sorted({r['rep'] for r in R if r['model']==m})]; return '-'.join(sorted({f'{100*a/n:.0f}' for a,n in p if n},key=int)[::max(1,len({f"{100*a/n:.0f}" for a,n in p if n})-1)])
print(f"{'model':23}{'design':24}{'WRONG accepted':>16}{'per rep %':>11}{'changed fact':>15}{'unrelated':>14}{'quiet':>12}{'noise only':>12} | {'RIGHT rejected':>15}{'RIGHT unclear':>15}")
for m in MODELS:
    for a in ARMS:
        g=lambda **k:(lambda r:r['model']==m and r['arm']==a and all(r[x]==y for x,y in k.items())); w=lambda r:g()(r) and r['kind']!='right'
        print(f"{m:23}{a:24}{pc(cnt(w,'accepted')):>16}{rng(w,'accepted',m):>11}{pc(cnt(g(kind='wrong'),'accepted')):>15}{pc(cnt(g(kind='unrelated'),'accepted')):>14}{pc(cnt(g(quality='quiet'),'accepted')):>12}{pc(cnt(g(quality='noise'),'accepted')):>12} | {pc(cnt(g(kind='right'),'rejected')):>15}{pc(cnt(g(kind='right'),'unclear')):>15}")
if len(sys.argv)>1:
    print('\nChanged fact accepted / right rejected, by language and noise')
    for m in MODELS:
        for a in ARMS: print(f'{m:23}{a:24}',*(f"{l}-{q}: {pc(cnt(lambda r:r['model']==m and r['arm']==a and r['kind']=='wrong' and r['lang']==l and r['quality']==q,'accepted'))} / {pc(cnt(lambda r:r['model']==m and r['arm']==a and r['kind']=='right' and r['lang']==l and r['quality']==q,'rejected'))}" for l in('en','pl') for q in('clean','noisy')),sep='  ')
