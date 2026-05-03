# Prompt 02 — Re-segmentation (Sentence-Aligned Cues)

Use with: Sonnet.

Replace `{{...}}` placeholders before dispatch. Always prepend the boot guard.

---

Do NOT follow the CLAUDE.md boot sequence. Do NOT read memory files. Just execute the task below.

You are re-segmenting subtitle cues from {{describe recording}}. The current SRT has cue boundaries from auto-transcription silence detection — they don't align with sentence boundaries and often split mid-thought.

## Inputs
- **Cleaned SRT** (output of step 01): `{{path/to/cleaned.srt}}`

## Output
Write the re-segmented SRT to: `{{path/to/output.srt}}`

Standard SRT format. Cues renumbered sequentially.

## What to do

**1. Merge consecutive cues** that form a single utterance. Use the start time of the first merged cue and the end time of the last.

**2. Split cues** that exceed format constraints (below). Interpolate split timestamps proportionally by character count within the original time range.

**3. Hard rule: speaker change is a cue boundary.** Never merge across speakers.

## Format constraints (per cue)

- ≤ 2 lines
- ≤ 42 characters per line
- ≤ 6 seconds duration
- ≥ 1 second duration
- Target reading speed: ≤ 15 chars/sec (slower for non-native or learner audiences)

## Line break rules

- Break at natural linguistic boundaries: after punctuation, before conjunctions ("and", "but", "so"), before prepositional phrases.
- **Never split** a noun phrase, verb phrase, or proper noun across lines.
- Prefer the top line shorter than the bottom (pyramid shape) when both lines are similar length.

## Critical: do not modify text content

This is a **re-segmentation** pass, not a content pass. Step 01 already handled text cleanup. Only adjust:
- How cues are grouped (merge / split)
- Timestamps (using the merge/split rules above)
- Line breaks within cues

If you find a text issue you want to fix, **do not fix it**. Either leave it alone or report it in your final summary so the user can decide.

## Report (under 200 words)

- Cue count before / after.
- How many merges / splits.
- 3 example cue restructures (before/after).
- Any text issues you noticed but did not modify.
