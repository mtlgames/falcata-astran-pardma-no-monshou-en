"""Unit tests for tools/debug/save.py (PS1 memory card save editor)."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools" / "debug"))
import save  # noqa: E402


def make_dummy_card():
    """Minimal synthetic 131072-byte PS1 card with BISLPS-00010FALCATA0 in blocks 1..4."""
    card = bytearray(save.CARD_SIZE)
    card[0:2] = b"MC"
    card[127] = save.frame_xor(card[0:128])
    # Block 1 head, 2-3 mid, 4 end
    entries = [(1, 0x51, 32768, 1, save.SAVE_NAME), (2, 0x52, 0, 2, b""), (3, 0x52, 0, 3, b""), (4, 0x53, 0, 0xFFFF, b"")]
    for slot, state, size, nxt, name in entries:
        off = slot * 128
        card[off] = state
        struct.pack_into("<IH", card, off + 4, size, nxt)
        card[off + 10 : off + 10 + len(name)] = name
        card[off + 127] = save.frame_xor(card[off : off + 128])
    # Put 3 members on force 0 so --max-stats/--all-items exercise character updates
    payload = bytearray(4 * save.BLOCK_SIZE)
    struct.pack_into("<6h", payload, save.FORCES_OFF + 0x1E, 0, 48, 49, -1, -1, -1)
    return save.write_payload(bytes(card), [1, 2, 3, 4], payload)


class SaveEditorTests(unittest.TestCase):
    def test_find_blocks_and_edit_roundtrip(self):
        base = make_dummy_card()
        blocks = save.find_save_blocks(base)
        self.assertEqual(blocks, [1, 2, 3, 4])

        class Args:
            chapter = 3
            turn = 7
            force = 0
            ruby = 123
            silver = 456
            max_stats = False
            all_items = True
            char_name = ["0:TEST"]
            force_name = ["0:HEROES"]
            char_hp = ["0:77"]
            force_pos = ["0:4,2"]

        edited = save.edit_save(base, Args())
        self.assertEqual(len(edited), save.CARD_SIZE)
        # All directory frame XORs valid
        for slot in range(16):
            f = edited[slot * 128 : (slot + 1) * 128]
            self.assertEqual(save.frame_xor(f), f[127])
        p = save.read_payload(edited, blocks)
        self.assertEqual(struct.unpack_from("<hh", p, save.HDR_OFF + 6), (3, 7))
        fo = save.FORCES_OFF
        self.assertEqual(struct.unpack_from("<hh", p, fo + 0x16), (4, 2))
        self.assertEqual(struct.unpack_from("<hh", p, fo + 0x2A), (123, 456))
        self.assertEqual(struct.unpack_from("<h", p, fo + 0x2E)[0], 9)
        self.assertEqual(p[fo : fo + 16].decode("cp932"), "ＨＥＲＯＥＳ　　")
        co = save.CHARS_OFF
        self.assertEqual(p[co + 2 : co + 18].decode("cp932"), "ＴＥＳＴ　　　　")
        self.assertEqual(struct.unpack_from("<hh", p, co + 0x24), (77, 77))
        self.assertEqual(struct.unpack_from("<3h", p, co + 0x36), (0, 1, 2))

    def test_ascii_mode_and_members(self):
        base = make_dummy_card()

        class Args:
            chapter = 4
            turn = 99
            force = 0
            ruby = 999
            silver = 999
            max_stats = True
            all_items = False
            items = "5,10,12"
            members = "0,43,50,93,48,49"
            char_name = ["0:WWWWWWWW"]
            force_name = ["0:WWWWWWWW"]
            char_hp = None
            force_pos = None
            ascii = True

        edited = save.edit_save(base, Args())
        blocks = save.find_save_blocks(edited)
        p = save.read_payload(edited, blocks)
        fo = save.FORCES_OFF
        self.assertEqual(p[fo : fo + 16].rstrip(b"\x00"), b"WWWWWWWW")
        self.assertEqual(struct.unpack_from("<h", p, fo + 0x1A)[0], 6)
        self.assertEqual(struct.unpack_from("<6h", p, fo + 0x1E), (0, 43, 50, 93, 48, 49))
        co = save.CHARS_OFF
        self.assertEqual(p[co + 2 : co + 18].rstrip(b"\x00"), b"WWWWWWWW")
        self.assertEqual(struct.unpack_from("<3h", p, co + 0x36), (5, 10, 12))


if __name__ == "__main__":
    unittest.main()
