"""Exploratory: dedicated transcriber as the blind listener. Reuses the cases saved by run.py."""
import os,json,re,uuid,time,datetime,hashlib,threading,urllib.request,pathlib
from concurrent.futures import ThreadPoolExecutor
K=os.environ['OPENAI_API_KEY']; lock=threading.Lock()
def led(model,c,i=0,o=0):
    pass
def req(url,data,ct):
    for a in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url,data,{'Authorization':'Bearer '+K,'Content-Type':ct}),timeout=60))
        except Exception:
            if a==4: raise
            time.sleep(3*(a+1))
def tr(p):
    b='x'+uuid.uuid4().hex; f=lambda n,v:f'--{b}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}\r\n'.encode()
    d=f('model','gpt-4o-transcribe')+f('response_format','json')+f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'.encode()+p.read_bytes()+f'\r\n--{b}--\r\n'.encode()
    t=req('https://api.openai.com/v1/audio/transcriptions',d,'multipart/form-data; boundary='+b)['text']; led('gpt-4o-transcribe',p.stat().st_size/8000/60*.006); return p.stem,t
with ThreadPoolExecutor(6) as ex: T=dict(ex.map(tr,sorted(pathlib.Path('mp3').glob('*.mp3'))))
C={}
for l in open('raw-gemini-3.5-flash-lite.jsonl'):
    r=json.loads(l)
    if r['arm']=='one_step': C[r['cid'],r['audio'],r['kind']]=r
src=open('run.py').read(); RULE=re.search(r"^RULE='(.*)'$",src,re.M).group(1); R2=RULE[:-1]+', or nothing was said.'
def jd(c):
    t=T[c['audio']]; b={'model':'gpt-4.1-mini','messages':[{'role':'user','content':f'A speaker was asked to say this sentence: "{c["expected"]}"\nTranscript of what they said: "{t}"\n{R2}\nAnswer only with JSON: {{"verdict": "accepted" or "rejected"}}'}]}
    d=req('https://api.openai.com/v1/chat/completions',json.dumps(b).encode(),'application/json');u=d['usage'];led('gpt-4.1-mini',(u['prompt_tokens']*.4+u['completion_tokens']*1.6)/1e6,u['prompt_tokens'],u['completion_tokens'])
    v=json.loads(re.search(r'\{.*\}',d['choices'][0]['message']['content'],re.S).group(0))['verdict']; return {**{k:c[k] for k in('cid','audio','kind','lang','quality','expected')},'arm':'asr_blind','transcript':t,'verdict':v}
with ThreadPoolExecutor(12) as ex: O=list(ex.map(jd,C.values()))
open('new-asr.jsonl','w').write(''.join(json.dumps(o,ensure_ascii=False)+'\n' for o in O))
import collections; S=collections.Counter((o['kind'],o['lang'],o['quality'],o['verdict']) for o in O)
for k in sorted(S): print(*k,S[k])
for f in sorted(T):
    if f[:5] in('quiet','noise'): print(f,repr(T[f]))
