import json,wave,numpy as np
SR=16000
def rd(p): w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
def wr(p,x): w=wave.open(p,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());w.close()
def noise(n,s): f=np.fft.rfft(np.random.default_rng(s).standard_normal(n));f/=np.sqrt(np.maximum(np.arange(len(f)),20));y=np.fft.irfft(f,n);return y/np.sqrt((y**2).mean())
for i,r in enumerate(json.load(open('recordings.json'))):
    x=rd(f"audio/{r['id']}.wav"); x=x*0.08/np.sqrt((x**2).mean()); wr(f"audio/{r['id']}_clean.wav",x); wr(f"audio/{r['id']}_noisy.wav",(x+noise(len(x),i)*0.08*10**(-5/20))*0.7)
for i in range(4): wr(f'audio/quiet{i}.wav',noise(SR*3,100+i)*0.001); wr(f'audio/noise{i}.wav',noise(SR*3,200+i)*0.05)
import subprocess,pathlib,glob
pathlib.Path('mp3').mkdir(exist_ok=True)
for f in glob.glob('audio/*_clean.wav')+glob.glob('audio/*_noisy.wav')+glob.glob('audio/quiet*.wav')+glob.glob('audio/noise*.wav'): subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-c:a','libmp3lame','-b:a','64k','mp3/'+pathlib.Path(f).stem+'.mp3'],check=True)
