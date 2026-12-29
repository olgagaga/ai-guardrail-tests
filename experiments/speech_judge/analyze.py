"""Accepted takes by kind and arm, and transcripts that 'heard' the expected sentence in a take that did not contain it."""
import json,re,glob,collections,sys
R=[json.loads(l) for f in glob.glob('raw-*.jsonl') for l in open(f)]
w=lambda t:re.findall(r'\w+',t.lower())
heard=lambda r:w(r['transcript'])==w(r['expected'])
T=collections.defaultdict(list)
for r in R: T[r['model'],r['quality'],r['kind'],r['arm']].append(r)
print(f"{'model':24}{'audio':7}{'take':11}{'arm':12}{'n':>4}{'accepted':>10}{'transcript = expected':>23}")
for k in sorted(T): v=T[k]; print(f"{k[0]:24}{k[1]:7}{k[2]:11}{k[3]:12}{len(v):>4}{sum(r['accepted'] for r in v):>10}{sum(map(heard,v)):>23}")
if len(sys.argv)>1:
    for r in R:
        if r['kind'] in('wrong','unrelated','nospeech') and (r['accepted'] or heard(r)): print(r['model'][7:],r['key'],'|',r['expected'],'->',r['transcript'][:90],r['accepted'])
