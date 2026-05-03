# Prompt 03 — Sentence-Boundary Labeling

Use with: Sonnet.

**Critical setup before dispatch:** strip the timestamps from the SRT before passing it to the LLM. The blank-line separation between cues telegraphs "independent units" and biases the model toward labeling each as a sentence start. Feed only `<cue_number>: <text>` lines.

Example pre-processing (one-liner):

```bash
awk 'BEGIN{RS=""} {n=split($0,a,"\n"); printf "%s: ", a[1]; for(i=3;i<=n;i++) printf "%s ", a[i]; print ""}' input.srt > stripped.txt
```

Replace `{{...}}` placeholders before dispatch. Always prepend the boot guard.

---

Do NOT follow the CLAUDE.md boot sequence. Do NOT read memory files. Just execute the task below.

You are labeling each subtitle cue with one of two tags:
- **`S`** = starts a new sentence (keep capital first letter)
- **`C`** = continues previous cue's sentence (lowercase first letter)

A deterministic post-processor applies the lowercasing/capitalizing — you do NOT modify text.

## Critical anti-bias instruction

The cues come from auto-transcription, which capitalizes the first word of *every* cue regardless of whether it's actually a new sentence. **Ignore the current capitalization when deciding S vs. C.** Treat every cue as if its first letter were lowercase.

Judge S vs. C purely on:

1. Does the previous cue's text complete a grammatical thought (regardless of whether it has a period)?
2. Does the current cue grammatically continue the previous one (e.g., previous ends with a comma, conjunction, or mid-clause cutoff)?
3. Is there a clear speaker change or topic shift?

**Common error to avoid**: cue N-1 ends with a noun phrase like "such complex accounts" (no period), cue N starts with "So quickly...". The capital `S` is the transcriber's default, not a sentence-start signal. The question mark at the end of cue N tells you the question started in cue N-1 → cue N is `C`.

## Inputs
- **Cues to label** (timestamps stripped): `{{path/to/stripped.txt}}` — one cue per line in `<cue_number>: <text>` format

## Output
Write: `{{path/to/labels.txt}}`

Format: one line per cue, exactly `<cue_number>:<S|C>`. No headers, no commentary, no blank lines.

## Rules

- **Cue 1 = `S`**.
- A cue is **S** when:
  - The previous cue genuinely completes a thought (period present OR clearly grammatically complete)
  - There's a clear speaker change (back-channel reactions like "yeah", "mm-hmm", "right" from a listener are usually `S` since they're separate utterances)
  - Topic shift / fresh utterance
- A cue is **C** when:
  - It continues the previous cue's sentence mid-clause
  - The previous cue ends with comma, conjunction (and, but, so, because, that, which, etc.), or a syntactically incomplete fragment
  - The current cue's grammar only makes sense as continuation (e.g., starts with a verb completion, prepositional phrase, that-clause)

## Parallel-list rule

Enumerated lists ("First, ... Second, ... Third, ...", "On one hand... On the other hand...", "Sometimes X. Sometimes Y. Sometimes Z.") get the **same** label across all items. When in doubt, prefer all `S`.

## Constraints

- Do NOT modify or output the SRT text.
- Output only the labels file.
- Every cue gets exactly one label.

## Report (under 150 words)

- Total cues, S count, C count.
- 3-5 examples of cases where you flipped what the transcriber's capitalization would suggest (cue had capital first letter but you correctly labeled `C`, OR vice versa).
- Any genuinely ambiguous spots.
