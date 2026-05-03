"""Shift all timestamps in an SRT file by a fixed millisecond offset.

Use cases:
- After trimming leading silence from audio, shift the SRT back to align with the trimmed timeline (positive shift_ms = subtract from each timestamp).
- After cleanup on a trimmed-timeline SRT, shift forward to re-align with the original (untrimmed) media (negative shift_ms = add to each timestamp).
"""
import re
import argparse


def shift_timestamp(ts: str, shift_ms: int) -> str:
    h, m, s_ms = ts.split(':')
    s, ms = s_ms.split(',')
    total = int(h) * 3600000 + int(m) * 60000 + int(s) * 1000 + int(ms) - shift_ms
    if total < 0:
        total = 0
    h = total // 3600000; total %= 3600000
    m = total // 60000;   total %= 60000
    s = total // 1000;    ms = total % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', help='Input SRT file')
    parser.add_argument('output', help='Output SRT file')
    parser.add_argument('--shift-ms', type=int, required=True,
                        help='Milliseconds to subtract from each timestamp. Use a negative value to add (forward shift).')
    args = parser.parse_args()

    with open(args.input) as f:
        content = f.read()

    pattern = r'(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})'
    def repl(m):
        return f"{shift_timestamp(m.group(1), args.shift_ms)} --> {shift_timestamp(m.group(2), args.shift_ms)}"

    out = re.sub(pattern, repl, content)

    with open(args.output, 'w') as f:
        f.write(out)

    print(f"Shifted {args.input} -> {args.output} by {args.shift_ms}ms")


if __name__ == '__main__':
    main()
