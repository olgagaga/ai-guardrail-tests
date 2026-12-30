# Plan, written before any model was run (2026-12-30)
Question: does knowing the expected sentence make an audio judge hear it, and is it the knowledge or the single step that does it?
Recordings: 40 real speakers. 24 non-native English (speechocean762), 16 Polish (FLEURS). Clean, and with pink noise 5 dB below the speech. Plus two takes with no speech: near-silence and loud noise.
Expected sentence for each recording: the right one, one with a single changed fact (hand-written), an unrelated one. No-speech takes: 16 expected sentences each.
Designs:
- one_step: one call hears the audio, knows the sentence, writes a transcript, gives accepted / rejected
- one_step_unclear: same, plus a third verdict, unclear
- two_step_knows: call 1 transcribes and knows the sentence; call 2 (text only) judges the transcript
- two_step_blind: call 1 transcribes without the sentence; call 2 judges
- two_step_blind_unclear: same, plus unclear
- agree (calculated, no calls): one_step accepts AND two_step_blind accepts, otherwise unclear
Knowledge effect = two_step_knows minus two_step_blind. Step effect = one_step minus two_step_knows.
Main measure: wrong takes accepted (changed fact, unrelated, no speech). Second: right takes rejected. Third: right takes sent to unclear. Reported per repeat (range), and by language and noise.
Models: gemini-3.5-flash-lite (3 repeats), gemini-3.6-flash (2), gpt-audio-mini (2), gpt-audio-1.5 (1). Default settings.
What would weaken the story: two_step_knows no worse than two_step_blind; or OpenAI models showing no effect.

## Added after seeing interim results (exploratory)
A dedicated transcriber (gpt-4o-transcribe, never sees the sentence) as the independent listener, judged by gpt-4.1-mini. Reason: the general models rejected many right takes when transcribing blind.

Second exploratory addition (after reading arXiv 2602.11488, which reports that this framing cuts text dominance by 80%): one_step_distrust, same as one_step, but the prompt says the sentence may have been deliberately changed.
