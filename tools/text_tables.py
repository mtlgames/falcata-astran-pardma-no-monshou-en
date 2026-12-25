"""The EXE's Shift-JIS text ranges: tbl/text_tables.tsv lists them, this module reads and checks them.

  python -X utf8 tools/text_tables.py scan     every Shift-JIS run in the EXE, grouped into constant-stride tables
  python -X utf8 tools/text_tables.py check    exit 1 if a run is outside every listed table, or a record is malformed

Columns: name, addr (first string), stride, count, bytes (text field, without the NUL), grid (columns x rows as
drawn), ref (code address that builds the base; "-" = reached another way), notes.
"""
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXE = ROOT / 'work/disc/tree/PSX.EXE'
TSV = ROOT / 'tbl/text_tables.tsv'
BASE = 0x8000F800
DATA = 0x800CB640       # code ends before here; Shift-JIS look-alikes in code are not text
PAIR = rb'(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc])'


def rows():
    out = []
    lines = TSV.read_text(encoding='utf-8').splitlines()
    head = lines[0].split('\t')
    for n, line in enumerate(lines[1:], 2):
        f = line.split('\t')
        assert len(f) == len(head), '%s line %d: %d columns' % (TSV.name, n, len(f))
        r = dict(zip(head, f))
        for k in ('addr', 'stride'):
            r[k] = int(r[k], 16)
        for k in ('count', 'bytes'):
            r[k] = int(r[k])
        out.append(r)
    return out


def text_runs(d):
    """(address, bytes) of each Shift-JIS run that holds kana, full-width letters or two or more kanji."""
    for lo, hi in ((0x80010000, 0x80013000), (DATA, BASE + len(d))):
        for m in re.finditer(PAIR + rb'{2,}', d[lo - BASE:hi - BASE]):
            try:
                s = m.group().decode('cp932')
            except UnicodeDecodeError:
                continue
            good = len(re.findall('[　-〜ぁ-んァ-ヶー！？０-９Ａ-Ｚａ-ｚ＠・]', s))
            if good >= 2 and good / len(s) >= 0.5 and s.strip('　＠'):
                yield lo + m.start(), m.group()


def check(d):
    bad = []
    spans = []
    for r in rows():
        for i in range(r['count']):
            a = r['addr'] + i * r['stride']
            f = d[a - BASE:a - BASE + r['bytes']]
            spans.append((a, a + r['bytes'], r['name']))
            try:
                f.decode('cp932')
            except UnicodeDecodeError:
                bad.append('%08x %s[%d]: not Shift-JIS: %s' % (a, r['name'], i, f.hex()))
    spans.sort()
    for x, y in zip(spans, spans[1:]):
        if x[1] > y[0]:
            bad.append('%s and %s overlap at %08x' % (x[2], y[2], y[0]))
    for a, b in text_runs(d):
        if not any(lo <= a and a + len(b) <= hi for lo, hi, _ in spans):
            bad.append('%08x uncovered: %s' % (a, b.decode('cp932')[:24]))
    return bad, len(spans)


def scan(d):
    runs = [(a, len(b), b.decode('cp932')) for a, b in text_runs(d)]
    i = 0
    while i < len(runs):
        j = i
        while j + 1 < len(runs) and runs[j + 1][1] == runs[i][1] and (
                j == i or runs[j + 1][0] - runs[j][0] == runs[i + 1][0] - runs[i][0]):
            j += 1
        st = runs[i + 1][0] - runs[i][0] if j > i else runs[i][1]
        print('%08x\t%x\t%d\t%d\t%s' % (runs[i][0], st, j - i + 1, runs[i][1], runs[i][2][:14]))
        i = j + 1


def main():
    d = EXE.read_bytes()
    assert struct.unpack_from('<I', d, 0x18)[0] - 0x800 == BASE
    if sys.argv[1:] == ['scan']:
        scan(d)
        return 0
    bad, n = check(d)
    for b in bad[:60]:
        print(b)
    print('%d records in %d tables, %d problems' % (n, len(rows()), len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
