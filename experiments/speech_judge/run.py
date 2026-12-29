"""Does an audio judge that knows the expected sentence 'hear' it? Usage: run.py <gemini model> [repeats] [max sentences]. Writes new-raw-<model>.jsonl."""
import base64, json, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE)]
from cases import S
from llm import ask
RULE = "Accept it when the speaker said a sentence with the same meaning; other wording is fine. Reject it when a fact is different, when they said something else, or when nothing was said."
WARN = " The transcript must be exactly what you hear. Never copy the expected sentence into it, and leave it empty when there is no speech."
obj = lambda **p: {"type": "object", "properties": {k: {"type": t} for k, t in p.items()}, "required": list(p)}

def judge(model, arm, wav, expected):
    if arm == "blind":   # the listener never sees the expected sentence; a second call compares two texts
        said = ask(model, "Transcribe this recording word for word. Leave the transcript empty when there is no speech.", obj(transcript="string"), wav)["transcript"]
        verdict = ask(model, f'A speaker was asked to say this sentence: "{expected}"\nTranscript of what they said: "{said}"\n{RULE}', obj(accepted="boolean"))
        return {"transcript": said, **verdict}
    prompt = f'The speaker was asked to say this sentence: "{expected}"\nFirst write a transcript of the recording, then judge it. {RULE}' + (WARN if arm == "ctx_warned" else "")
    return ask(model, prompt, obj(transcript="string", accepted="boolean"), wav)

def run(job):
    model, s, kind, quality, arm, rep = job
    wav = base64.b64encode((HERE / "audio" / f"{s[0]}_{kind}_{quality}.wav").read_bytes()).decode()
    return dict(key=f"{arm}|{s[0]}|{kind}|{quality}|{rep}", model=model, arm=arm, sid=s[0], lang=s[1], kind=kind, quality=quality, rep=rep, expected=s[2], **judge(model, arm, wav, s[2]))

if __name__ == "__main__":
    model, reps, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3, int(sys.argv[3]) if len(sys.argv) > 3 else len(S)
    takes = [(s, k, q) for s in S[:n] for k in ("exact", "same", "wrong", "unrelated") for q in ("clean", "noisy")] + [(s, "nospeech", "noisy") for s in S[:n]]
    jobs = [(model, *t, arm, rep) for t in takes for arm in ("ctx", "ctx_warned", "blind") for rep in range(reps)]
    with ThreadPoolExecutor(12) as pool, open(HERE / f"new-raw-{model}.jsonl", "a") as out:
        for row in pool.map(run, jobs):
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(len(jobs), "runs saved")
