"""PS1 TIM images: parse, write back byte-exact, render to PNG.

  python -X utf8 tools/tim.py render FILE.TIM.. --out DIR [--pal N] [--zoom N]
  python -X utf8 tools/tim.py info FILE.TIM..

`parse(data).tobytes() == data` holds for every TIM on the disc (tests/test_tim.py).
"""
import argparse
import os
import struct

BPP = {0: 4, 1: 8, 2: 16, 3: 24}


class Tim:
    def __init__(self, flags, clut_rect, clut, rect, pixels, tail=b''):
        self.flags = flags
        self.clut_rect = clut_rect      # (x, y, w, h) in VRAM halfwords, or None
        self.clut = clut                # raw bytes
        self.rect = rect                # (x, y, w, h), w in halfwords
        self.pixels = pixels            # raw bytes
        self.tail = tail                # bytes after the image block

    @property
    def bpp(self):
        return BPP[self.flags & 3]

    @property
    def size(self):
        return self.rect[2] * 16 // self.bpp, self.rect[3]

    def palette(self, n=0):
        """Palette n as 16 or 256 (r, g, b, a) tuples; raw 0x0000 is transparent."""
        count = 16 if self.bpp == 4 else 256
        vals = struct.unpack_from('<%dH' % count, self.clut, n * count * 2)
        return [rgba(v) for v in vals]

    def palettes(self):
        return len(self.clut) // (32 if self.bpp == 4 else 512) if self.clut else 0

    def indices(self):
        """One byte per pixel (4 and 8 bpp only)."""
        if self.bpp == 8:
            return bytes(self.pixels)
        out = bytearray(len(self.pixels) * 2)
        out[0::2] = bytes(b & 15 for b in self.pixels)
        out[1::2] = bytes(b >> 4 for b in self.pixels)
        return bytes(out)

    def set_indices(self, idx):
        if self.bpp == 8:
            data = bytes(idx)
        else:
            data = bytes(a | b << 4 for a, b in zip(idx[0::2], idx[1::2]))
        assert len(data) == len(self.pixels)
        self.pixels = data

    def tobytes(self):
        out = struct.pack('<II', 0x10, self.flags)
        if self.clut_rect:
            out += struct.pack('<IHHHH', 12 + len(self.clut), *self.clut_rect) + self.clut
        out += struct.pack('<IHHHH', 12 + len(self.pixels), *self.rect) + self.pixels
        return out + self.tail

    def image(self, pal=0, transparent=(255, 0, 255)):
        from PIL import Image
        w, h = self.size
        if self.bpp == 16:
            vals = struct.unpack('<%dH' % (w * h), self.pixels)
            img = Image.new('RGB', (w, h))
            img.putdata([rgba(v)[:3] for v in vals])
            return img
        img = Image.frombytes('P', (w, h), self.indices())
        flat = []
        for r, g, b, a in self.palette(pal):
            flat += (r, g, b) if a else transparent
        img.putpalette(flat + [0] * (768 - len(flat)))
        return img


def rgba(v):
    r, g, b = v & 31, v >> 5 & 31, v >> 10 & 31
    return r << 3 | r >> 2, g << 3 | g >> 2, b << 3 | b >> 2, 0 if v == 0 else 255


def parse(data):
    magic, flags = struct.unpack_from('<II', data, 0)
    if magic != 0x10:
        raise ValueError('not a TIM (magic %#x)' % magic)
    o, clut_rect, clut = 8, None, b''
    if flags & 8:
        n, *r = struct.unpack_from('<IHHHH', data, o)
        clut_rect, clut = tuple(r), data[o + 12:o + n]
        o += n
    n, *r = struct.unpack_from('<IHHHH', data, o)
    return Tim(flags, clut_rect, clut, tuple(r), data[o + 12:o + n], data[o + n:])


def load(path):
    with open(path, 'rb') as f:
        return parse(f.read())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['render', 'info'])
    ap.add_argument('files', nargs='+')
    ap.add_argument('--out', default='work/tim')
    ap.add_argument('--pal', type=int, default=0)
    ap.add_argument('--zoom', type=int, default=1)
    a = ap.parse_args()
    for p in a.files:
        t = load(p)
        if a.cmd == 'info':
            print(p, '%dbpp' % t.bpp, 'size', t.size, 'vram', t.rect, 'clut', t.clut_rect, 'tail', len(t.tail))
            continue
        os.makedirs(a.out, exist_ok=True)
        img = t.image(a.pal)
        if a.zoom > 1:
            img = img.convert('RGB').resize((img.width * a.zoom, img.height * a.zoom), 0)
        dst = os.path.join(a.out, os.path.splitext(os.path.basename(p))[0] + '.png')
        img.save(dst)
        print(dst)


if __name__ == '__main__':
    main()
