import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import exo_sim

class ExoTest(unittest.TestCase):
    def test_erasure(self):
        for a in range(-5, 6):
            for b in range(-5, 6):
                a, b = exo_sim.Fraction(a), exo_sim.Fraction(b)
                code = exo_sim.encode(a, b)
                self.assertEqual(exo_sim.recover_01(code[0], code[1]), (a, b))
                self.assertEqual(exo_sim.recover_02(code[0], code[2]), (a, b))
                self.assertEqual(exo_sim.recover_12(code[1], code[2]), (a, b))

    def test_xor_erasure_code(self):
        for a in range(64):
            for b in range(64):
                code = exo_sim.encode_xor(a, b)
                self.assertEqual(exo_sim.recover_xor_01(code[0], code[1]), (a, b))
                self.assertEqual(exo_sim.recover_xor_02(code[0], code[2]), (a, b))
                self.assertEqual(exo_sim.recover_xor_12(code[1], code[2]), (a, b))

    def test_parity_single_flip(self):
        for x in range(16):
            for bit in range(4):
                self.assertNotEqual(exo_sim.parity4(exo_sim.flip_bit(x, bit)), exo_sim.parity4(x))

    def test_otp_involution(self):
        for m in range(16):
            for k in range(16):
                self.assertEqual((m ^ k) ^ k, m)

    def test_quorum_intersection(self):
        qs = [m for m in range(16) if exo_sim.popcount4(m) >= 3]
        for a in qs:
            for b in qs:
                self.assertTrue(exo_sim.quorum_intersect(a, b))

    def test_quorum_7(self):
        for a in range(128):
            for b in range(128):
                if exo_sim.popcount_n(7, a) >= 5 and exo_sim.popcount_n(7, b) >= 5:
                    self.assertTrue(exo_sim.quorum_intersect_n(7, 5, a, b))

    def test_quorum_general_thresholds(self):
        for n, t in [(4, 3), (5, 3), (6, 4), (7, 5)]:
            qs = [f for f in range(1 << n) if exo_sim.popcount_n(n, f) >= t]
            for a in qs:
                for b in qs:
                    self.assertTrue(exo_sim.quorum_intersect_n(n, t, a, b))

    def test_parity8_single_flip(self):
        for x in range(256):
            for bit in range(8):
                self.assertNotEqual(exo_sim.parity8(x ^ (1 << bit)), exo_sim.parity8(x))

    def test_parity_arbitrary_width_flip(self):
        for w in range(1, 13):
            xs = range(1 << w) if w <= 8 else range(256)
            for x in xs:
                for b in range(w):
                    self.assertNotEqual(exo_sim.parity_n(w, x ^ (1 << b)),
                                        exo_sim.parity_n(w, x))

    def test_multi_flip_radiation_parity(self):
        lists = [[], [0], [0, 1], [3, 3, 3], [1, 2, 3, 4, 5], [0, 0, 7, 7]]
        for w in range(1, 13):
            for x in [0, 1, 2, 7, 15, 42, 255, 1023]:
                for bits in lists:
                    if any(b >= w for b in bits):
                        continue
                    y = exo_sim.fold_flips(x, bits)
                    p0 = exo_sim.parity_n(w, x)
                    p1 = exo_sim.parity_n(w, y)
                    self.assertEqual(p1, p0 ^ exo_sim.odd_b(len(bits)))

    def test_majority_of_3(self):
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    m = exo_sim.maj3(a, b, c)
                    if a == b: self.assertEqual(m, a)
                    if a == c: self.assertEqual(m, a)
                    if b == c: self.assertEqual(m, b)

    def test_latency_and_causality(self):
        self.assertLessEqual(exo_sim.delivery(0, 2, exo_sim.Fraction(1, 2)), exo_sim.delivery(0, 3, exo_sim.Fraction(1, 2)))
        a, b, c = (0, 0), (2, 1), (5, 3)
        self.assertTrue(exo_sim.causal(a, b) and exo_sim.causal(b, c) and exo_sim.causal(a, c))
        self.assertFalse(exo_sim.causal(a, (1, 2)))

    def test_epoch_ratchet(self):
        for cur in range(24):
            for received in range(24):
                nxt = exo_sim.ratchet(cur, received)
                self.assertGreaterEqual(nxt, cur)
                self.assertEqual(exo_sim.ratchet(nxt, received), nxt)
                if received <= cur:
                    self.assertEqual(nxt, cur)
                if cur < received:
                    self.assertEqual(nxt, received)

    def test_replay_guard(self):
        seen = []
        for pid in range(16):
            if pid % 2 == 0:
                seen = exo_sim.admit_packet(seen, pid)
                self.assertIsNotNone(seen)
                self.assertIn(pid, seen)
        for pid in range(16):
            if pid % 2 == 0:
                self.assertIsNone(exo_sim.admit_packet(seen, pid))
            else:
                new_seen = exo_sim.admit_packet(seen, pid)
                self.assertIsNotNone(new_seen)
                self.assertEqual(len(new_seen), len(seen) + 1)
                self.assertEqual(len(set(new_seen)), len(new_seen))
                for old in seen:
                    self.assertIn(old, new_seen)

    def test_combined_ingest_epoch_replay(self):
        cur, seen = 3, [(2, 7), (3, 1)]
        nxt, seen2 = exo_sim.ingest_packet(cur, seen, 3, 1)
        self.assertGreaterEqual(nxt, cur)
        self.assertEqual(nxt, 3)
        self.assertEqual(seen2, seen)
        nxt, seen2 = exo_sim.ingest_packet(cur, seen, 5, 1)
        self.assertEqual(nxt, 5)
        self.assertIn((5, 1), seen2)
        for old in seen:
            self.assertIn(old, seen2)
        nxt2, seen3 = exo_sim.ingest_packet(nxt, seen2, 5, 1)
        self.assertEqual(nxt2, 5)
        self.assertEqual(seen3, seen2)

    def test_causal_antisymmetry(self):
        pts = [(t, x) for t in range(6) for x in range(-3, 4)]
        for a in pts:
            for b in pts:
                if exo_sim.causal(a, b) and exo_sim.causal(b, a):
                    self.assertEqual(a, b)

    def test_store_and_forward_custody(self):
        q = [1, 2, 3]
        q2 = exo_sim.enqueue(q, 4)
        self.assertEqual(len(q2), len(q) + 1)
        self.assertIsNone(exo_sim.deliver_one([], []))
        pending, delivered = exo_sim.deliver_one(q2, [9])
        self.assertEqual(pending, [2, 3, 4])
        self.assertIn(1, delivered)
        self.assertEqual(len(pending) + len(delivered),
                         len(q2) + 1)
        self.assertEqual(len(delivered), 2)

    def test_frame(self):
        self.assertEqual(exo_sim.FRAME_BYTES, 64)
        self.assertEqual(exo_sim.FIELD_OFFSETS[0], 0)
        for i, (off, size) in enumerate(zip(exo_sim.FIELD_OFFSETS, exo_sim.FIELD_SIZES)):
            nxt = (exo_sim.FIELD_OFFSETS[i + 1] if i + 1 < len(exo_sim.FIELD_OFFSETS)
                   else exo_sim.FRAME_BYTES)
            self.assertEqual(off + size, nxt)

if __name__ == "__main__":
    unittest.main()
