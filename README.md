# subtitled-video

A [Claude Code](https://claude.com/claude-code) skill that turns a raw Whisper-style SRT into clean, sentence-aligned, properly-cased subtitles, then optionally produces a subtitled video.

Optimized for **long-form spoken-word audio** where preserving the speaker's actual words — including disfluencies — matters more than producing polished prose.

---

## Why this exists

Existing tools cluster at the bookends:

- **Transcribers** (Whisper, ElevenLabs, etc.) produce raw output with mishearings, lowercase runs, missing punctuation, and silence-detected cue boundaries that don't match sentence boundaries.
- **Encoders** (ffmpeg) burn or mux subtitles into video.

The middle — turning raw transcription into broadcast-quality subtitles **without rewriting the speaker's words** — is mostly DIY. Single-pass LLM cleanup tools tend to "improve" phrasing, strip "um"s and "you know"s, and turn casual speech into prose.

This skill codifies a **multi-stage pipeline** with one core architectural rule: the LLM never modifies the SRT directly. It emits judgments (labels, segmentation calls); deterministic Python scripts make the actual edits. The split is the only reliable way to get LLM judgment quality without LLM rewriting drift.

## Pipeline

```
Audio + SRT
    │
    ├─[0]─▶ (optional) Trim leading silence + shift SRT
    │
    ├─[1]─▶ Conservative LLM text cleanup
    │       (proper nouns, capitalization, punctuation —
    │        preserves disfluencies, false starts, repetitions)
    │
    ├─[2]─▶ LLM re-segmentation
    │       (sentence-aligned cues, ≤2 lines, ≤42 chars/line, etc.)
    │
    ├─[3]─▶ LLM sentence-boundary labeling
    │       (anti-bias prompt; LLM emits S/C labels per cue —
    │        does NOT touch text)
    │
    ├─[4]─▶ Deterministic case-fix script
    │       (lowercases continuation cues, capitalizes sentence starts,
    │        protects proper nouns + acronyms)
    │
    ├─[5]─▶ Heuristic suspect-flagging for human review
    │
    └─[6]─▶ ffmpeg mux (soft) or burn (hard)
            └─▶ Subtitled MP4
```

## Key design rule: "LLM proposes, code disposes"

Every iteration that let an LLM edit the SRT directly produced one of:
- Stripped disfluencies ("yeah", "um", "I mean") even when explicitly told to keep them.
- "Smoothed" phrasing that no longer matched what the speaker said.
- Inconsistent fixes across long files.

The split-architecture keeps text edits *deterministic* (you can audit every change) while still benefiting from LLM judgment on classification tasks (proper noun spelling, sentence boundaries, parallel-list detection).

## Installation

This is a Claude Code skill. Drop the directory into your project's skills folder:

```bash
git clone https://github.com/<user>/subtitled-video .claude/skills/subtitled-video
```

Claude Code picks up the skill automatically. Trigger it with phrases like *"make a subtitled video"*, *"clean up these subtitles"*, *"polish this Whisper SRT"*.

For the burn-in (hard-subs) path, you'll need an ffmpeg build that includes `libass`. Homebrew's default formula does not — use the `homebrew-ffmpeg/ffmpeg` tap:

```bash
brew tap homebrew-ffmpeg/ffmpeg
brew install homebrew-ffmpeg/ffmpeg/ffmpeg
```

## Adapting for other agents

This skill is built for Claude Code, but the core artifacts are portable:

- **`SKILL.md`** — the orchestration recipe. Plain markdown, agent-agnostic. Adapt the sub-agent dispatch syntax for your harness.
- **`prompts/`** — the LLM prompts as standalone markdown files. Use them with any model that follows instructions reasonably well (Claude Sonnet 4.x or equivalent recommended for the cleanup and labeling steps; smaller models drift on the conservative-cleanup constraint).
- **`scripts/`** — pure Python, no dependencies beyond stdlib. Drop into any pipeline.

The split-architecture pattern (LLM emits labels → script applies them) is the load-bearing idea. You can re-implement the orchestration in any agent framework as long as you preserve that split.

## Built with Claude Code

This skill was built and refined inside [Claude Code](https://claude.com/claude-code) — Anthropic's CLI agent — which provided the file I/O, sub-agent dispatch (Sonnet for cleanup/labeling, Haiku for cheaper classifications), and ffmpeg orchestration in a single conversation loop. The pipeline depends on a tool-using agent runtime; it is not a single-shot script.

The LLM steps require Claude API access (or an equivalent model). Approximate cost is small — a 60-minute audio file runs through cleanup + labeling in around $1-2 worth of tokens with Sonnet 4.x at standard pricing, plus whatever your transcriber costs (Whisper local = free, ElevenLabs = paid).

## Limitations and roadmap

**v1 (current):**
- Single-track soft subs (mov_text in MP4) or burned-in styled ASS.
- No automatic speaker labeling — assumes a single primary speaker with occasional back-channel reactions.

**v1.1 ideas:**
- Automatic speaker tagging (LLM step) feeding into ASS-with-positioning output, so simultaneous speakers render at different on-screen positions instead of being serialized.
- Configurable styling profiles (lecture / interview / dialogue).
- Optional integration with `whisperX` for word-level timestamp alignment as a step 0.5.

## License

MIT — see [LICENSE](./LICENSE).
