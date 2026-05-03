"""Apply sentence-boundary labels to an SRT file.

Reads a labels file (one `<cue_number>:<S|C>` per line). For each cue:
- If labeled C and first letter is uppercase: lowercase it (continuation cue).
- If labeled S and first letter is lowercase: capitalize it (new sentence).
- Skips proper nouns, "I"/contractions, and all-caps acronyms.

Usage:
    python3 decap_with_labels.py <srt_in> <labels_file> <srt_out> [--proper-nouns names.txt]
"""
import re
import argparse


# Default protected words (always keep their original casing).
DEFAULT_KEEP_CAPS = {
    "I", "I'm", "I'll", "I've", "I'd",
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
}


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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('srt_input', help='Input SRT file')
    parser.add_argument('labels', help='Labels file (one `<cue_number>:<S|C>` per line)')
    parser.add_argument('output', help='Output SRT file')
    parser.add_argument('--proper-nouns', help='File with one proper noun per line, added to the keep-caps allowlist')
    args = parser.parse_args()

    keep_caps = set(DEFAULT_KEEP_CAPS)
    if args.proper_nouns:
        with open(args.proper_nouns) as f:
            for line in f:
                w = line.strip()
                if w:
                    keep_caps.add(w)

    labels = {}
    with open(args.labels) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            num, lab = line.split(':')
            labels[int(num)] = lab.strip()

    with open(args.srt_input) as f:
        raw = f.read()

    blocks = re.split(r'\n\s*\n', raw.strip())
    cues = [parse_cue(b) for b in blocks]
    cues = [c for c in cues if c is not None]

    lowered = 0
    raised = 0
    skipped_proper = 0

    for i, (idx, ts, text) in enumerate(cues):
        lab = labels.get(idx)
        if lab not in ('C', 'S') or not text:
            continue
        m = re.match(r'^([\s\-—"\'\(\[]*)([A-Za-z])(\w*)', text)
        if not m:
            continue
        prefix, first_letter, rest_word = m.groups()
        first_word = first_letter + rest_word

        if lab == 'C':
            if not first_letter.isupper():
                continue
            if first_word in keep_caps:
                skipped_proper += 1
                continue
            # All-caps acronym: leave alone (e.g. AI, CSM, NAM, NAMs)
            if len(first_word) >= 2 and first_word[:2].isupper():
                skipped_proper += 1
                continue
            new_text = text[:len(prefix)] + first_letter.lower() + text[len(prefix) + 1:]
            cues[i] = (idx, ts, new_text)
            lowered += 1
        elif lab == 'S':
            if not first_letter.islower():
                continue
            new_text = text[:len(prefix)] + first_letter.upper() + text[len(prefix) + 1:]
            cues[i] = (idx, ts, new_text)
            raised += 1

    out = '\n\n'.join(f"{idx}\n{ts}\n{text}" for idx, ts, text in cues) + '\n'
    with open(args.output, 'w') as f:
        f.write(out)

    print(f"Lowered {lowered} cues, raised {raised} cues. Skipped {skipped_proper} (proper nouns / acronyms / I).")


if __name__ == '__main__':
    main()
