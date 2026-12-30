"""Pick real recordings: non-native English (speechocean762, CC BY 4.0) and Polish (FLEURS pl_pl, CC BY 4.0). Selection rule is fixed here, before any model is run."""
import json,urllib.request,time,subprocess,pathlib
from concurrent.futures import ThreadPoolExecutor
pathlib.Path('audio').mkdir(exist_ok=True)
def rows(ds,cfg,split,off,n):
    u=f'https://datasets-server.huggingface.co/rows?dataset={ds}&config={cfg}&split={split}&offset={off}&length={n}'
    for a in range(5):
        try: return json.load(urllib.request.urlopen(u,timeout=50))['rows']
        except Exception:
            if a==4: raise
            time.sleep(4*(a+1))
def get(j):
    i,u,_=j; d=urllib.request.urlopen(u,timeout=60).read(); p=pathlib.Path(f'audio/{i}.bin'); p.write_bytes(d)
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(p),'-ac','1','-ar','16000','-c:a','pcm_s16le',f'audio/{i}.wav'],check=True); p.unlink()
with ThreadPoolExecutor(5) as ex:
    so=[r['row'] for b in ex.map(lambda o:rows('mispeech/speechocean762','default','test',o,100),range(0,2500,100)) for r in b]
    fl=[r['row'] for b in ex.map(lambda o:rows('google/fleurs','pl_pl','validation',o,100),range(0,300,100)) for r in b]
pick=[];sp=set();tx=set()
for r in so:   # adults, every word read, clearly understandable by human rating, 6+ words, one per speaker and text
    if r['age']>=16 and r['completeness']==10 and r['accuracy']>=7 and len(r['text'].split())>=6 and r['speaker'] not in sp and r['text'] not in tx: sp.add(r['speaker']);tx.add(r['text']);pick.append(r)
J=[(f'so{n+1:02d}',r['audio'][0]['src'],dict(lang='en',text=r['text'],accuracy=r['accuracy'])) for n,r in enumerate(pick[:24])]
seen=set();f2=[]
for r in sorted(fl,key=lambda r:r['num_samples']):
    if r['raw_transcription'] not in seen and len(r['raw_transcription'].split())>=6: seen.add(r['raw_transcription']);f2.append(r)
J+=[(f'fl{n+1:02d}',r['audio'][0]['src'],dict(lang='pl',text=r['raw_transcription'],fleurs_id=r['id'])) for n,r in enumerate(f2[:16])]
with ThreadPoolExecutor(6) as ex: list(ex.map(get,J))
json.dump([dict(id=i,**m) for i,_,m in J],open('recordings.json','w'),ensure_ascii=False,indent=1)
for i,_,m in J: print(i,m.get('accuracy',''),m['text'])
print(len(so),len(pick),len(fl))
