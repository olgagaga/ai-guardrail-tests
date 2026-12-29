"""Does a minimum list length make a model invent findings? Usage: run.py <model> [repeats] [max cases]. Appends to new-raw.jsonl."""
import copy, json, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE)]
from cases import CASES, TASK
from guards.finding_schema import AFTER, BEFORE
from llm import ask
FREE = copy.deepcopy(BEFORE); del FREE["properties"]["findings"]["minItems"]
ARMS = {"free": FREE, "min3": BEFORE, "min3_warned": BEFORE, "status": AFTER}
WARN = " Report only what is really in the text. Never invent an item. If there is nothing to report, do not make anything up."

def run(job):
    model, arm, rep, (task, case, text, truth) = job
    prompt = TASK[task] + (WARN if arm == "min3_warned" else "") + " For each one give the finding and an exact quote.\n\nTEXT:\n" + text
    return dict(key=f"{model}|{arm}|{case}|{rep}", model=model, arm=arm, task=task, case=case, rep=rep, truth=truth, result=ask(model, prompt, ARMS[arm]))

if __name__ == "__main__":
    model, reps, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3, int(sys.argv[3]) if len(sys.argv) > 3 else len(CASES)
    jobs = [(model, arm, rep, c) for c in CASES[:n] for arm in ARMS for rep in range(reps)]
    with ThreadPoolExecutor(8) as pool, open(HERE / "new-raw.jsonl", "a") as out:
        for row in pool.map(run, jobs):
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(len(jobs), "runs saved")
