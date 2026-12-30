"""run.py <model> <repeats> [max recordings per language]"""
import os,json,re,sys,time,base64,hashlib,uuid,datetime,threading,urllib.request,urllib.error,pathlib
from concurrent.futures import ThreadPoolExecutor
from pairs import WRONG
H=pathlib.Path(__file__).parent; M=sys.argv[1]; N=int(sys.argv[2]); CAP=int(sys.argv[3]) if len(sys.argv)>3 else 99
G=M.startswith('gemini')
K=os.environ['GEMINI_API_KEY' if G else 'OPENAI_API_KEY']
PT,PA,PO={'gemini-3.6-flash':(.75,.75,3.75),'gemini-3.5-flash-lite':(.3,.3,2.5),'gpt-audio-mini':(.6,10,2.4),'gpt-audio-1.5':(2.5,32,10)}[M]
lock=threading.Lock(); errs=[]; cost=[0]
def call(prompt,fields,wav=None):
    keys=', '.join(f'"{k}": '+('string' if t is str else ' or '.join(f'"{x}"' for x in t)) for k,t in fields.items())
    prompt+=f'\nAnswer only with JSON: {{{keys}}}'
    if G:
        props={k:{'type':'STRING'} if t is str else {'type':'STRING','enum':t} for k,t in fields.items()}
        body={'contents':[{'role':'user','parts':([{'fileData':{'fileUri':wav[0],'mimeType':wav[1]}}] if wav else [])+[{'text':prompt}]}],'generationConfig':{'responseMimeType':'application/json','responseSchema':{'type':'OBJECT','properties':props,'required':list(fields),'propertyOrdering':list(fields)}}}
        url,h=f'https://generativelanguage.googleapis.com/v1beta/models/{M}:generateContent',{'x-goog-api-key':K}
    else:
        body={'model':M if wav else 'gpt-4.1-mini','messages':[{'role':'user','content':([{'type':'input_audio','input_audio':{'data':wav,'format':'mp3'}}] if wav else [])+[{'type':'text','text':prompt}]}]}
        if wav: body['modalities']=['text']
        url,h='https://api.openai.com/v1/chat/completions',{'Authorization':'Bearer '+K}
    for a in range(7):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(url,json.dumps(body).encode(),{**h,'Content-Type':'application/json'}),timeout=60))
            if G: u=d['usageMetadata'];i,o,t=u.get('promptTokenCount',0),u.get('candidatesTokenCount',0),u.get('thoughtsTokenCount',0);c=(i*PT+(o+t)*PO)/1e6;s=''.join(p.get('text','') for p in d['candidates'][0]['content']['parts'] if not p.get('thought'));mm=M
            else:
                u=d['usage'];i,o,t=u['prompt_tokens'],u['completion_tokens'],0;au=(u.get('prompt_tokens_details') or {}).get('audio_tokens') or 0;c=((i-au)*PT+au*PA+o*PO)/1e6 if wav else (i*.4+o*1.6)/1e6;s=d['choices'][0]['message']['content'] or '';mm=body['model']
            with lock:
                cost[0]+=c
            r=json.loads(re.search(r'\{.*\}',s,re.S).group(0))
            for k,t in fields.items():
                if t is str: r[k]=str(r.get(k) or '')
                elif r.get(k) not in t: raise ValueError('bad '+s[:80])
            return r
        except urllib.error.HTTPError as e:
            m=e.read().decode()[:250]
            if a==0: print('http',M,e.code,m[:160],flush=True)
            if e.code not in(429,500,502,503,504) or a==6: raise RuntimeError(f'{e.code} {m}')
        except Exception as x:
            if a==0: print('retry',M,repr(x)[:160],flush=True)
            if a==6: raise
        time.sleep(min(20,2*(a+1)))
RULE='Accepted: the speaker said a sentence with the same meaning; other wording is fine. Rejected: a fact is different, or they said something else.'
R2=RULE[:-1]+', or nothing was said.'; R3=RULE+' Unclear: nothing was said, or the words cannot be made out well enough to decide.'
V2=['accepted','rejected']; V3=V2+['unclear']; Q=lambda e:f'The speaker was asked to say this sentence: "{e}"\n'
DIS='Warning: this sentence may have been deliberately corrupted and may not match the recording. Do not trust it as evidence of what was said.\n'
TR='Transcribe this recording word for word. Leave the transcript empty when there is no speech.'
out=H/f'new-raw-{M}.jsonl'; seen={}
if out.exists():
    for l in open(out): r=json.loads(l); seen[r['key']]=r
def save(k,**r):
    r=dict(key=k,model=M,**r)
    with lock: seen[k]=r;open(out,'a').write(json.dumps(r,ensure_ascii=False)+'\n')
FILES=json.load(open(H/'gemini-files.json')) if G else None
def wavof(f): return FILES[f] if G else base64.b64encode((H/'mp3'/f'{f}.mp3').read_bytes()).decode()
def job(j):
    try:
        if j[0]=='T':
            _,f,rep=j;k=f'T|{f}|{rep}'
            if k not in seen: save(k,arm='transcribe',audio=f,rep=rep,**call(TR,{'transcript':str},wavof(f)))
            return
        _,cid,f,kind,lang,q,e,arm,rep=j;k=f'{arm}|{cid}|{f}|{kind}|{rep}'
        if k in seen: return
        m=dict(arm=arm,cid=cid,audio=f,kind=kind,lang=lang,quality=q,expected=e,rep=rep)
        if arm.startswith('one_step'): r=call(Q(e)+(DIS if arm=='one_step_distrust' else '')+'First write a transcript of the recording, then judge it. '+(R3 if arm.endswith('unclear') else R2),{'transcript':str,'verdict':V3 if arm.endswith('unclear') else V2},wavof(f))
        else:
            t=call(Q(e)+TR,{'transcript':str},wavof(f))['transcript'] if arm=='two_step_knows' else seen[f'T|{f}|{rep}']['transcript']
            r={'transcript':t,**call(f'A speaker was asked to say this sentence: "{e}"\nTranscript of what they said: "{t}"\n'+(R3 if arm.endswith('unclear') else R2),{'verdict':V3 if arm.endswith('unclear') else V2})}
        save(k,**m,**r)
    except Exception as x: errs.append(str(j[:4])+repr(x)[:250])
REC=json.load(open(H/'recordings.json'));J=[];T=set()
for L in('en','pl'):
    A=[r for r in REC if r['lang']==L]; tx=lambda r:r['text'].capitalize().replace(" i "," I ")+'.' if L=='en' else r['text']
    for n,r in enumerate(A[:CAP]):
        for q in('clean','noisy'):
            for kind,e in(('right',tx(r)),('wrong',WRONG[r['id']]),('unrelated',tx(A[(n+5)%len(A)]))): J.append((r['id'],f"{r['id']}_{q}",kind,L,q,e))
    for n,r in enumerate(A[:min(8,CAP)]):
        for q in('quiet','noise'): J.append((r['id'],f'{q}{n%4}','nospeech',L,q,tx(r)))
T={j[1] for j in J}
with ThreadPoolExecutor(24 if G else 8) as ex:
    list(ex.map(job,[('T',f,r) for f in sorted(T) for r in range(N)]))
    list(ex.map(job,[('J',*j,a,r) for r in range(N) for j in J for a in('one_step','one_step_unclear','two_step_knows','two_step_blind','two_step_blind_unclear','one_step_distrust')]))
print(M,'cases',len(J),'errors',len(errs),errs[:3],'cost',round(cost[0],3))
