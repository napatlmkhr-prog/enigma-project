"""My own tests for enigma.py (run: python -m unittest -v test_enigma_student.py)."""

import unittest

from enigma import ALPHABET, REFLECTOR_B, ROTOR_SPECS, Plugboard, Reflector, Rotor, make_machine


def rotor(name="I", position="A"):
    wiring, notch = ROTOR_SPECS[name]
    return Rotor(name, wiring, notch, position)


class TestEnigmaStudent(unittest.TestCase):
    def test_01_reference_vectors(self):
        self.assertEqual(make_machine().process_text("AAAAA"), "BDZGO")
        self.assertEqual(make_machine().process_text("HELLOWORLD"), "ILBDAAMTAZ")

    def test_02_invalid_plugboard_pairs(self):
        bad = [("AB", "BC"), ("AA",), ("A",), ("ABC",), ("A1",), (1,),
               tuple(a + b for a, b in zip(ALPHABET[:11], ALPHABET[11:22]))]
        for pairs in bad:
            with self.subTest(pairs=pairs), self.assertRaises(ValueError):
                Plugboard(pairs)
        # exactly 10 pairs is allowed
        self.assertEqual(len(Plugboard(tuple(a + b for a, b in zip(ALPHABET[:10], ALPHABET[10:20]))).pairs), 10)

    def test_03_plugboard_pairs_property_is_immutable_and_normalized(self):
        board = Plugboard(("dc", "BA"))
        self.assertEqual(board.pairs, ("AB", "CD"))
        self.assertIsInstance(board.pairs, tuple)
        self.assertEqual([board.swap(i) for i in range(5)], [1, 0, 3, 2, 4])

    def test_04_rotor_position_validation(self):
        r = rotor()
        r.position = "d"
        self.assertEqual(r.position, "D")
        for bad in ("", "AB", "1", "?", None, 3):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                r.position = bad
        self.assertEqual(r.position, "D")  # failed assignments change nothing

    def test_05_rotor_forward_backward_inverse_all_positions(self):
        for name in ROTOR_SPECS:
            r = rotor(name)
            for pos in ALPHABET:
                r.position = pos
                for x in range(26):
                    self.assertEqual(r.backward(r.forward(x)), x)

    def test_06_rotor_wraps_and_notches(self):
        r = rotor("I", "Z")
        r.advance()
        self.assertEqual(r.position, "A")
        for name, notch in (("I", "Q"), ("II", "E"), ("III", "V")):
            self.assertTrue(rotor(name, notch).at_notch)
            self.assertFalse(rotor(name, "A").at_notch)

    def test_07_double_step_and_left_rotor_turnover(self):
        m = make_machine(positions="ADU")
        seen = []
        for _ in range(3):
            m.encipher_letter("A")
            seen.append(m.positions)
        self.assertEqual(seen, ["ADV", "AEW", "BFX"])
        # a normal (non double-step) turnover: right at V -> middle moves only
        m = make_machine(positions="AAV")
        m.encipher_letter("A")
        self.assertEqual(m.positions, "ABW")

    def test_08_nonletters_are_ignored_and_do_not_step(self):
        m = make_machine()
        self.assertEqual(m.process_text("  123 !? "), "")
        self.assertEqual(m.positions, "AAA")
        self.assertEqual(make_machine().process_text("HELLO, WORLD 42!"),
                         make_machine().process_text("helloworld"))

    def test_09_round_trip_needs_fresh_machine(self):
        settings = dict(positions="MCK", pairs=("AB", "CD", "EF"))
        ct = make_machine(**settings).process_text("ATTACK")
        self.assertEqual(make_machine(**settings).process_text(ct), "ATTACK")
        used = make_machine(**settings)
        used.process_text("ATTACK")
        self.assertNotEqual(used.process_text(ct), "ATTACK")  # reused machine is wrong

    def test_10_no_letter_encrypts_to_itself(self):
        m = make_machine(positions="QEV", pairs=("AB", "XY"))
        text = "ABCDEFGHIJKLMNOPQRSTUVWXYZ" * 5
        out = m.process_text(text)
        self.assertTrue(all(a != b for a, b in zip(text, out)))

    def test_11_reflector_rejects_bad_wiring(self):
        for bad in (ALPHABET, "A" * 26, REFLECTOR_B[:-1],
                    "BCADEFGHIJKLMNOPQRSTUVWXYZ"):  # 3-cycle: not reciprocal
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                Reflector(bad)

    def test_12_set_positions_is_atomic(self):
        m = make_machine(positions="ADU")
        for bad in ("A?A", "AB", "ABCD", "12A"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                m.set_positions(bad)
            self.assertEqual(m.positions, "ADU")

    def test_13_duplicate_rotors_rejected(self):
        with self.assertRaises(ValueError):
            make_machine(order=("I", "I", "II"))
        with self.assertRaises(ValueError):
            make_machine(order=("I", "II", "IV"))


if __name__ == "__main__":
    unittest.main()
