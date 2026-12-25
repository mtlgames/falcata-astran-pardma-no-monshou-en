"""Whole-EXE MIPS listing with resolved lui pairs, call targets and function heads.

  python -X utf8 tools/psxdis.py work/disc/tree/PSX.EXE work/re/psx.asm [START END]

Each line: address, raw word, instruction, and `; =ADDR "text"` where a lui + addiu/ori/load/store pair builds an
address. `== FUNC` marks every jal target, with its callers. Linear sweep: data inside the range shows as junk.
"""
import collections
import re
import struct
import sys

import capstone

LOADS = {'lw', 'lh', 'lhu', 'lb', 'lbu', 'sw', 'sh', 'sb', 'lwl', 'lwr', 'swl', 'swr'}


def text_at(d, base, a):
    o = a - base
    if not 0x800 <= o < len(d):
        return ''
    b = d[o:o + 48].split(b'\0')[0]
    if len(b) < 3:
        return ''
    try:
        s = b[:len(b) & ~1].decode('cp932') if b[0] >= 0x80 else b.decode('ascii')
    except UnicodeDecodeError:
        return ''
    return ' "%s"' % s.replace('\n', '\\n') if s.isprintable() or '\n' in s else ''


def main():
    d = open(sys.argv[1], 'rb').read()
    base = struct.unpack_from('<I', d, 0x18)[0] - 0x800
    start = int(sys.argv[3], 16) if len(sys.argv) > 3 else 0x80014400
    end = int(sys.argv[4], 16) if len(sys.argv) > 4 else base + len(d)
    md = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS32 | capstone.CS_MODE_LITTLE_ENDIAN)
    callers = collections.defaultdict(list)
    for a in range(start, end, 4):
        w = struct.unpack_from('<I', d, a - base)[0]
        if w >> 26 == 3:
            callers[0x80000000 | (w & 0x3ffffff) << 2].append(a)
    hi = {}
    with open(sys.argv[2], 'w', encoding='utf-8', newline='\n') as out:
        for a in range(start, end, 4):
            raw = d[a - base:a - base + 4]
            if a in callers:
                hi.clear()
                c = callers[a]
                out.write('\n== FUNC %08x callers %d: %s\n' % (a, len(c), ' '.join('%08x' % x for x in c[:12])))
            w = struct.unpack('<I', raw)[0]
            ins = next(md.disasm(raw, a), None)
            if ins is None:
                out.write('%08x %08x .word\n' % (a, w))
                continue
            op, args, note = ins.mnemonic, ins.op_str, ''
            f = re.findall(r'\$\w+|-?0x[0-9a-f]+|-?\d+', args)
            if op == 'lui':
                hi[f[0]] = int(f[1], 0) << 16
            elif op in ('addiu', 'ori') and len(f) == 3 and f[1] in hi:
                v = hi[f[1]] + int(f[2], 0) & 0xffffffff
                note = '; =%08x%s' % (v, text_at(d, base, v))
                if f[0] != f[1]:
                    hi.pop(f[0], None)
                else:
                    hi.pop(f[0])
            elif op in LOADS and len(f) == 3 and f[2] in hi:
                note = '; @%08x' % (hi[f[2]] + int(f[1], 0) & 0xffffffff)
                if op[0] == 'l':
                    hi.pop(f[0], None)
            elif f and op not in ('addu', 'jal', 'j', 'jr', 'nop') and op[0] not in 'bs':
                hi.pop(f[0], None)
            out.write('%08x %08x %-7s %-28s %s\n' % (a, w, op, args, note))


if __name__ == '__main__':
    main()
