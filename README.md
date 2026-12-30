# Two ways AI checks invent evidence

An AI check can turn a visible failure into a believable wrong result. This repository shows two ways it happens and what fixes each one.

1. **The output format forbids the true answer.** A schema that demands at least three findings gets three, even when there are none. Removing the minimum fixes most of it, and an honest option ("none found") fixes the rest.
2. **The prompt contaminates the evidence.** A model that listens to a recording and knows the expected sentence may "hear" that sentence. An "unclear" option barely helps, because the model believes it heard it. A second listener that never sees the sentence does help.

![One listener knows the sentence, the other never sees it, and disagreement becomes unclear](two-listeners.svg)

This is a small teaching harness. The checks are simplified from a real language-learning app.

## Run the tests (no API key)

    python3 -m unittest -v

Each guard has a `before` and an `after` version. The `before` tests pass only while the old bug can still be shown.

| Guard | Input that breaks it | Before | After |
|---|---|---|---|
| Accent check | already correct | "Café" for "café" becomes wrong | capital letters are ignored |
| Required list of findings | nothing to find | an empty list is not allowed | a `none_found` status comes first |
| Accept when the model is down | checker unavailable | looks like a real pass | marked `not_checked` and reported |

## Experiment 1: a minimum list length

24 short texts, 4 models, 3 repeats, 1,152 runs.

| Output rule | Runs with extra items |
|---|---|
| At least 3 items, fewer than 3 real ones | 432 of 432 |
| No minimum | 11 of 288 |
| `none_found` or `found` first, no minimum | 0 of 288 |

With a minimum of 3, extra items are unavoidable, so 432 of 432 is not a surprise. Look at what the models wrote to fill the list, and at the runs that were told never to invent an item. All 11 extras without a minimum were GPT-4.1 listing "none" as an item.

    cd experiments/min_items && python3 analyze.py

## Experiment 2: an audio judge that knows the expected sentence

16 sentences (8 English, 8 Polish), spoken by an AI voice. Each has takes with the exact sentence, the same meaning, one changed fact and an unrelated sentence, all clean and noisy, plus one take with only noise.

Wrong takes accepted (changed fact, unrelated or only noise):

| Judge | Gemini 3.5 Flash-Lite (3 repeats) | Gemini 3.6 Flash (1 run) |
|---|---|---|
| Hears the audio and knows the expected sentence | 122 of 240 | 13 of 80 |
| Same, told never to copy the sentence | 110 of 240 | 13 of 80 |
| Transcribes first without the sentence, then compares | 0 of 240 | 0 of 80 |

With only noise, Flash-Lite accepted 41 of 48 takes; Flash accepted 0 of 16.

Transcribing first has a price. It rejected right answers: 73 of 192 with Flash-Lite and 30 of 64 with Flash, mostly in noise. A real product needs a third result, such as "I couldn't hear that, please try again".

    cd experiments/speech_judge && python3 analyze.py

## Experiment 3: real voices, six judge designs

40 recordings of real people: 24 non-native English speakers and 16 Polish readers, clean and with noise added, plus takes with no speech. Each recording is judged against the right sentence, a sentence with one changed fact and an unrelated one. The [plan](experiments/speech_judge_real_voices/PLAN.md) was written before any model was run.

Wrong takes accepted:

| Design | Gemini 3.5 Flash-Lite | Gemini 3.6 Flash | gpt-audio-mini | gpt-audio-1.5 |
|---|---|---|---|---|
| One step, knows the sentence | 43% | 24% | 62% | 34% |
| One step, may say "unclear" | 39% | 20% | 56% | 34% |
| One step, warned the sentence may be wrong (exploratory) | 45% | 30% | 68% | 31% |
| Two steps, listener knows the sentence | 61% | 39% | 57% | 33% |
| Two steps, listener never sees it | 0% | 0% | 2% | 2% |
| Two steps, never sees it, may say "unclear" | 0% | 0% | 2% | 1% |
| Two listeners, disagreement is "unclear" | 0% | 0% | 2% | 1% |
| Same, with a dedicated transcriber (exploratory) | 2% | 1% | 2% | 1% |

Right takes not accepted (rejected or "unclear"):

| Design | Gemini 3.5 Flash-Lite | Gemini 3.6 Flash | gpt-audio-mini | gpt-audio-1.5 |
|---|---|---|---|---|
| One step, knows the sentence | 2% | 1% | 7% | 1% |
| One step, may say "unclear" | 3% | 1% | 8% | 0% |
| One step, warned the sentence may be wrong (exploratory) | 1% | 1% | 3% | 1% |
| Two steps, listener knows the sentence | 1% | 2% | 3% | 2% |
| Two steps, listener never sees it | 62% | 53% | 56% | 38% |
| Two steps, never sees it, may say "unclear" | 63% | 53% | 53% | 35% |
| Two listeners, disagreement is "unclear" | 62% | 53% | 57% | 39% |
| Same, with a dedicated transcriber (exploratory) | 39% | 39% | 43% | 39% |

With three seconds of near-silence, the one-step judge accepted 104 of 128 runs. Repeats per model, in table order: 3, 2, 2, 1.

- **Knowing the sentence is the cause.** In the two-step designs, the only difference is whether the listener sees the sentence.
- **Two steps alone don't fix it**, and an "unclear" option changes little. A warning that the sentence may be wrong didn't help here, although it did in the first paper below, which used a different task and older models.
- **The price is real.** The blind listener misunderstands accents and noise, so many right answers become "unclear". A dedicated transcription model (tested after the plan was written, so exploratory) lowers that price but let a few wrong answers through; see `asr.jsonl`. On clean recordings it still sent back about one right answer in five.

Earlier research describes the same effect as text dominance: [When Audio-LLMs Don't Listen](https://arxiv.org/abs/2602.11488) and [When Audio and Text Disagree](https://arxiv.org/abs/2508.15407).

    cd experiments/speech_judge_real_voices && python3 analyze.py detail

## Limits

- Experiments 1 and 2 use invented texts and AI voices. Experiment 3 uses real voices, but people read sentences aloud; nobody was talking freely.
- The noise is artificial. In experiment 2 it is louder than the speech; in experiment 3 it is quieter (by 5 dB).
- The changed sentences were written by an AI assistant.
- Runs of the same text or recording are not independent.
- In experiment 3, a text-only model (GPT-4.1 mini) does the comparing for the OpenAI audio models.
- The split between "says none" and "false finding" in experiment 1 is a rough word rule.
- Models change. Results are from 29 and 30 December 2026.

## Run the experiments again

Set `GEMINI_API_KEY` (and `OPENAI_API_KEY` for GPT models). This costs money.

    python3 experiments/min_items/run.py gemini-3.5-flash-lite
    python3 experiments/speech_judge/run.py gemini-3.5-flash-lite

For experiment 3 (needs NumPy and ffmpeg):

    cd experiments/speech_judge_real_voices
    python3 fetch.py && python3 prep.py && python3 upload.py
    python3 run.py gemini-3.5-flash-lite 3

New results go to `new-raw*.jsonl` and don't change the recorded ones.

## Data credits

The recordings are not stored here; `fetch.py` downloads them. [speechocean762](https://www.openslr.org/101) (CC BY 4.0) and [FLEURS](https://huggingface.co/datasets/google/fleurs) (CC BY 4.0). Changes: level adjusted, noise added, converted to MP3. The sentences in `recordings.json` come from these datasets.
