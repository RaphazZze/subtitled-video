# Prompt 01 — Conservative Text Cleanup

Use with: Sonnet (judgment + faithfulness).

Replace `{{...}}` placeholders with concrete values before dispatch. Always prepend the boot guard line.

---

Do NOT follow the CLAUDE.md boot sequence. Do NOT read memory files. Just execute the task below.

You are cleaning a raw transcription SRT (e.g. from Whisper). The transcript is of {{describe the recording: e.g. "a 52-minute business call"}}. The audience is {{describe audience}}.

We want a **faithful transcript** with light formatting polish — NOT an edited version. Do not smooth, paraphrase, or remove the speaker's words.

## Inputs
- **Source SRT**: `{{path/to/source.srt}}`
- **Proper nouns reference** (optional): `{{path/to/context.md}}` — read for proper-noun spellings only

## Output
Write the cleaned SRT to: `{{path/to/output.srt}}`

Standard SRT format. Cues renumbered sequentially.

## What to fix (ONLY these)

1. **Capitalization** — start of sentences, proper nouns, "I".
2. **Punctuation** — add commas, periods, question marks where clearly needed for readability. Do not invent dramatic punctuation (em-dashes, colons) where speakers used a comma's worth of pause.
3. **Proper nouns and clear mishearings** — use the reference file for confirmed spellings. Examples to look out for: company names, product names, people's names, technical jargon. Cross-check against the reference; do not invent.
4. **Obvious typos** the transcriber produced (e.g., a homophone substitution that the surrounding context clearly disambiguates).

## What NOT to do

- **Do NOT remove or smooth disfluencies.** Keep every: "yeah", "yeah yeah", "um", "uh", "you know", "I mean", "like", "sort of", "kind of", "right?", "okay", "mm-hmm".
- **Do NOT remove false starts or repetitions.** "I — I think we should" stays as "I — I think we should". "It's, it's a great idea" stays.
- **Do NOT rephrase for flow.** If someone says "the thing about it is that it kind of does the work for me, you know," do not turn it into "It does the work for me." Keep the original words.
- **Do NOT merge two thoughts into a polished sentence.** If the transcript has "yeah, so basically what I'm thinking is" leave it that way.
- **Do NOT invent words.** If something is unclear and you can't confirm via the reference file, leave the transcriber's version or mark `[?]`. Do not substitute a plausible word.

## Sanity check before writing

Did you keep "yeah" / "you know" / hesitations? They should appear hundreds of times in a long-form spoken recording. If your output has substantially fewer than the input, you've over-edited — start over.

## Report (under 200 words)

- Cue count before / after.
- Count of "yeah" occurrences in input vs output (sanity check).
- 3 example before/after pairs (preferring cues that show conservative handling — disfluency kept, mishearing fixed).
- Any low-confidence calls (e.g., uncertain proper nouns, ambiguous mishearings).
