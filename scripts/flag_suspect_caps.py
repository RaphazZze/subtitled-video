"""Flag adjacent SRT cue pairs that are likely sentence-case errors.

Heuristic: if cue N-1 doesn't end with `.`, `!`, `?`, `…` AND cue N starts with a
capital letter that isn't a proper noun, "I", or an all-caps acronym — surface it
for human review. These are the cues most likely to be miscapitalized continuations
that automated labeling missed.

Usage:
    python3 flag_suspect_caps.py <srt> [--proper-nouns names.txt] > suspects.md
"""
import re
import sys
import argparse


DEFAULT_KEEP_CAPS = {
    "I", "I'm", "I'll", "I've", "I'd",
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
}

SENTENCE_END = set('.!?…')


def parse_cue(block):
    lines = block.split('\n')
    if len(lines) < 2:
        return None
    try:
        idx = int(lines[0].strip())
    except ValueError:
        return None
    ts = lines[1] if len(lines) > 1 else ''
    text = '\n'.join(lines[2:]) if len(lines) > 2 else ''
    return idx, ts, text


def last_meaningful_char(text: str) -> str:
    stripped = text.rstrip(' \n\t"\')]}>')
    return stripped[-1] if stripped else ''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('srt', help='SRT file to scan')
    parser.add_argument('--proper-nouns', help='File with one proper noun per line')
    args = parser.parse_args()

    keep_caps = set(DEFAULT_KEEP_CAPS)
    if args.proper_nouns:
        with open(args.proper_nouns) as f:
            for line in f:
                w = line.strip()
                if w:
                    keep_caps.add(w)

    with open(args.srt) as f:
        raw = f.read()

    blocks = re.split(r'\n\s*\n', raw.strip())
    cues = [parse_cue(b) for b in blocks]
    cues = [c for c in cues if c is not None]

    print("# Suspect mid-sentence capitalization\n")
    print("Each item: previous cue ends mid-thought, current cue starts with a capital. Likely a continuation that should be lowercased — but a few will be genuinely new sentences (Whisper just dropped the period). Quick-scan and flip the ones that are wrong.\n")

    flagged = 0
    for i in range(1, len(cues)):
        prev_text = cues[i - 1][2]
        last = last_meaningful_char(prev_text)
        if last in SENTENCE_END:
            continue
        text = cues[i][2]
        m = re.match(r'^([\s\-—"\'\(\[]*)([A-Za-z])(\w*)', text)
        if not m:
            continue
        prefix, first_letter, rest_word = m.groups()
        if not first_letter.isupper():
            continue
        first_word = first_letter + rest_word
        if first_word in keep_caps:
            continue
        if len(first_word) >= 2 and first_word[:2].isupper():
            continue
        idx_prev, _, _ = cues[i - 1]
        idx_cur, _, _ = cues[i]
        flagged += 1
        prev_oneline = prev_text.replace('\n', ' ')
        cur_oneline = text.replace('\n', ' ')
        print(f"- [ ] **Cue {idx_cur}** (after cue {idx_prev}):")
        print(f"  - Prev: `{prev_oneline}`")
        print(f"  - Curr: `{cur_oneline}`")
        print()

    print(f"---\n*{flagged} suspect boundaries flagged.*", file=sys.stderr)


if __name__ == '__main__':
    main()
