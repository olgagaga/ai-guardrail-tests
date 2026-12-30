"""Upload each clip once to the Gemini Files API (files expire after 48 h)."""
import os,json,urllib.request,pathlib
from concurrent.futures import ThreadPoolExecutor
K=os.environ['GEMINI_API_KEY']
def up(p):
    for a in range(5):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request('https://generativelanguage.googleapis.com/upload/v1beta/files?uploadType=media',p.read_bytes(),{'x-goog-api-key':K,'Content-Type':'audio/mp3'}),timeout=60)); return p.stem,d['file']['uri'],d['file']['mimeType']
        except Exception as e:
            if a==4: raise
F=[p for p in sorted(pathlib.Path('mp3').glob('*.mp3'))]
with ThreadPoolExecutor(6) as ex: r=list(ex.map(up,F))
json.dump({n:[u,m] for n,u,m in r},open('gemini-files.json','w')); print(len(r),r[0])
