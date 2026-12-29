# Three inputs for every AI guardrail

A guardrail can turn a visible failure into a believable one. Before you ship one, test it on:

1. **An answer that is already correct.** Does the guard leave it alone?
2. **A case with nothing to find.** Can the guard say so?
3. **A moment when the checker is unavailable.** Does the result say it wasn't checked?

This is a small teaching harness. The accent check, the findings schema and the speech judge are simplified from a real language-learning app. The fallback guard is a general example. All texts and recordings here are invented.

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

## Limits

- Texts and recordings are synthetic. Recordings use one speech model with four voices; the noise is artificial and louder than the speech (by 5 dB), so some noisy takes are hard to understand.
- Runs of the same text or recording are not independent.
- The split between "says none" and "false finding" is a rough word rule in `analyze.py`.
- Models change. Results are from 29 December 2026.

## Run the experiments again

Set `GEMINI_API_KEY` (and `OPENAI_API_KEY` for GPT models). This costs money.

    python3 experiments/min_items/run.py gemini-3.5-flash-lite
    python3 experiments/speech_judge/run.py gemini-3.5-flash-lite

New results go to `new-raw*.jsonl` and don't change the recorded ones.
