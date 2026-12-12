"""My own phase 2 tests (run: python -m unittest -v test_bombe_student.py)."""
import unittest

from bombe_starter_simplified import (
    BombeSimulator, CandidateChecker, CribMenu, crib_alignments, normalize,
)
from enigma_starter_simplified import make_machine

ORDER = ('I', 'II', 'III')
CRIB = 'WETTERVORHERSAGE'
CASE_A = 'CLLRHUOGSYSDBJNMEBPBEVSGHYBSB'
CASE_B = 'PBFOFEPATRCLANWUMDYLLECSCMBTU'
FULL_PLAINTEXT = 'WETTERVORHERSAGEFOLGTAMMORGEN'


class TestBombeStudent(unittest.TestCase):
    def test_01_invalid_crib_and_alignment(self):
        self.assertEqual(crib_alignments('AB', 'ABC'), [])          # crib too long
        self.assertEqual(crib_alignments('QAXD', 'AB'), [0, 2])     # offset 1 collides
        with self.assertRaises(ValueError):
            CribMenu('QAXD', 'AB', 1)                               # collision
        with self.assertRaises(ValueError):
            CribMenu('QAXD', '123', 0)                              # empty after cleaning
        with self.assertRaises(ValueError):
            BombeSimulator(CASE_A, '!!!')
        self.assertEqual(normalize('Weather, 06:30!'), 'WEATHER')

    def test_02_intercept_a_no_plugboard(self):
        attack = BombeSimulator(CASE_A, CRIB)
        self.assertEqual(attack.alignments(), [0, 2, 3, 4, 7, 8, 11, 13])
        matches = attack.search_no_plugboard(orders=[ORDER])  # all offsets, all windows
        self.assertEqual(matches, [(ORDER, 'MCK', 0)])
        self.assertEqual(make_machine(positions='MCK').process_text(CASE_A), FULL_PLAINTEXT)

    def test_03_contradiction_is_rejected_and_skipped(self):
        attack = BombeSimulator(CASE_B, CRIB)
        menu = attack.menu(0)
        stops = attack.run_menu(menu, ORDER, ['PRA'], test_letter='E')
        self.assertEqual([s['guessed_partner'] for s in stops], ['N'])  # 25 contradict
        with self.assertRaises(ValueError):
            attack.propagate(menu, ORDER, 'PRA', 'E', 'A')
        with self.assertRaises(ValueError):                  # cable limit
            attack.propagate(menu, ORDER, 'PRA', 'E', 'N', max_pairs=1)

    def test_04_short_crib_gives_nonunique_candidates(self):
        ciphertext = make_machine(positions='MCK').process_text('WETTER')
        attack = BombeSimulator(ciphertext, 'WE')
        matches = attack.search_no_plugboard(orders=[ORDER], offsets=[0])
        self.assertGreater(len(matches), 1)                  # many false positives
        self.assertIn((ORDER, 'MCK', 0), matches)

    def test_05_partial_stop_is_not_a_full_key(self):
        attack = BombeSimulator(CASE_B, CRIB)
        stop = attack.run_menu(attack.menu(0), ORDER, ['PRA'])[0]
        self.assertEqual(stop['pairs'], ('AT', 'EN', 'RS'))
        self.assertEqual(stop['unresolved_edges'], 3)        # some edges unchecked
        checker = CandidateChecker(CASE_B, CRIB, 0)
        self.assertFalse(checker.check(ORDER, 'PRA', ('EN',))['matches_crib'])
        full = checker.check(ORDER, 'PRA', stop['pairs'])
        self.assertTrue(full['matches_crib'])
        self.assertEqual(full['plaintext'], FULL_PLAINTEXT)

    def test_06_other_candidate_windows_have_no_stops(self):
        attack = BombeSimulator(CASE_B, CRIB)
        self.assertEqual(attack.run_menu(attack.menu(0), ORDER, ['AAA', 'ZZZ']), [])


if __name__ == '__main__':
    unittest.main()
