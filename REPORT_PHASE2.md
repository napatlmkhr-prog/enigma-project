# Enigma Phase 2: Written Answers and Report

All results below were produced by running `bombe_starter_simplified.py` on the two classroom intercepts (synthetic, not historical). Rings are fixed at A.

## Part A: From encryption to cryptanalysis

**A1.1** Decrypting under 1,000 guessed keys always produces 1,000 outputs, whether the key is right or wrong. Only a candidate that looks like real plaintext, or that matches a known crib, is plausible, and a plausible candidate can still be wrong (a coincidence). So the result is a list to inspect, not 1,000 answers.

**A1.2** Several keys can be consistent with the same short crib, so the first match may be a false positive. Returning all matches lets us see how ambiguous the evidence is and lets us then verify each candidate on the rest of the ciphertext. It also makes the search deterministic and testable: it does not depend on the order in which candidates happen to be tried.

**A2.1** For ciphertext QAXD and crib AB: offset 0 (A≠Q, B≠A) is valid; offset 1 (A = A) is invalid; offset 2 (A≠X, B≠D) is valid. The valid alignments are **[0, 2]**.

**A2.2** No. The filter only removes alignments that are impossible. An alignment that survives is merely *not excluded*; the crib may not actually be there (the sender may have written something else).

**A2.3** `crib_alignments(ciphertext, crib)` slides the normalized crib along the normalized ciphertext and keeps only offsets with no equal letters in the same position. If the crib is longer than the ciphertext, `range(len(ct) - len(crib) + 1)` is empty, so the function returns `[]` (checked by `test_01`).

**A3.1** Edges: A—C (0), B—D (1), B—E (2), A—E (3). The graph is a path C–A–E–B–D with two links labelled by position. The position label matters because the rotors step on every keypress: the substitution at index 0 is different from the one at index 3, so the edge A—E at index 3 cannot be treated as the same wire as any other edge.

**A3.2** A letter that appears in several edges links several constraints together, so one guess about it (for example its plugboard partner) propagates to many other letters and gives more chances to find a contradiction.

**A3.3** `degrees()` counts, for each letter, the edges where it is plaintext or ciphertext. `suggested_test_letter()` returns the letter with the highest degree, with ties broken alphabetically (`min` with the key `(-degree, letter)`).

## Part B: Exhaustive search without a plugboard

**B1.1** With a very short crib, many wrong keys also produce the same characters by chance, so the number of false positives grows. For a one-letter crib about 1/26 of all keys match at random.

**B1.2** Each trial changes the rotor windows. A reused machine would start from the end position of the previous trial, so it would not be testing the intended key.

**B2.1** Intercept A, crib WETTERVORHERSAGE (16 letters): valid offsets are **[0, 2, 3, 4, 7, 8, 11, 13]** (8 of 14 possible offsets; the other six contain a collision).

**B2.2** Offset 0, all 17,576 windows, order I–II–III: exactly one match, **MCK**.

**B2.3** Searching all 8 valid offsets: still only `(I-II-III, MCK, offset 0)`. No additional candidates. (Searching all 6 rotor orders as well, 105,456 keys, also returns only this one match, in 4.7 s.)

**B2.4** Decrypting the whole ciphertext with I–II–III at MCK gives **WETTERVORHERSAGEFOLGTAMMORGEN** ("weather forecast: follows in the morning"). I checked it by (1) comparing the crib slice, (2) noticing that the rest (FOLGT AM MORGEN) is meaningful German that was not part of the crib, and (3) re-encrypting the plaintext with a fresh machine at MCK and getting the intercept back.

**B3.1** With the order unknown: 3! × 26³ = 6 × 17,576 = **105,456**.

**B3.2** A 2-letter crib (WE) with the true setting gave **25** matching windows (about 17,576/676 ≈ 26 expected by chance). Only two letters must match, so many keys match by luck (`test_04`).

**B3.3** Measured: my implementation decrypts the prefix once per (order, window) and compares every offset, 105,456 keys in 4.7 s. A version that builds a machine for each (window, offset) took 5.5 s for only 17,576 keys, about 7 times slower per key with 8 valid offsets.

## Part C: Unknown plugboard

**C2.1** The two deductions contradict each other (a plugboard letter has only one partner), so this hypothesis is impossible. The program raises `ValueError` and `run_menu` discards that hypothesis.

**C2.2** The plugboard is a set of physical cables, so each swap is reciprocal: if S(E) = N then S(N) = E. `_assign` always installs both directions.

**C2.3** No. One deduced pair only fixes the letters it touches. Other letters, and menu edges that the propagation never reaches, remain undetermined, and a partial map may still be extended in several ways.

**C3.1** For Intercept B, offset 0, the highest-degree letter is **E** (degree 5; R has 4; A and T have 3).

**C3.2** E may simply not be plugged; then its partner is itself (S(E) = E). That is one of the 26 hypotheses, so partner E is included in the loop.

**C3.3** `propagate` repeatedly applies S(C_i) = R_i(S(P_i)) in both directions over all edges until nothing changes. `_assign` raises `ValueError` on a conflict, and `propagate` also raises if more than `max_pairs` (10) swaps would be needed.

**C3.4** Results of `run_menu(menu, I-II-III, ["AAA","PRA","ZZZ"])` with test letter E and all 26 partners:

| Window | Surviving stops |
|---|---|
| AAA | 0 |
| PRA | 1 (E↔N) |
| ZZZ | 0 |

The one stop at PRA has pairs **AT, EN, RS**, fixed letters **B, C, F, H, L, O, U**, 13 checked and **3 unchecked** edges. It is not necessarily a full key because it leaves 13 letters (D, G, I, J, K, M, P, Q, V, W, X, Y, Z) undetermined, and because 3 menu edges were never reached, so they could still contradict the hypothesis.

## Part D: Checking candidates

**D1.1** `matches_crib=True` requires: the right rotor order, the right starting windows, a complete plugboard (every cable), and the right crib offset; a fresh Phase 1 machine then must decrypt to the crib at that offset.

**D1.2** Yes. A wrong key may match a short crib by coincidence (see B3.2). Inspecting the rest of the plaintext (FOLGT AM MORGEN) gives much stronger evidence.

**D1.3** Using AT, EN, RS as the complete plugboard at PRA gives **WETTERVORHERSAGEFOLGTAMMORGEN**, which is recognizable German. The same text as Intercept A, so the unchecked edges were consistent. A weaker hypothesis, only EN, does not match (`test_05`).

## Report: candidates, checks, timing, reflections

* **Case A:** 8 valid offsets; the only exact match is I-II-III, **MCK**, offset 0; plaintext verified. Full order-unknown search: 105,456 keys, 4.7 s.
* **Case B:** window PRA, E↔N, pairs AT/EN/RS; AAA and ZZZ rejected by contradictions. The checker confirms the plaintext above.
* **Tests:** 8 public tests pass; 6 own tests in `test_bombe_student.py` (invalid crib, contradiction, nonunique candidates, partial stop vs full key, intercept A and B).
* **Reflection:** the exhaustive search is *sound and complete* inside its domain, while the propagation is *sound but not complete* (it can reject only what it reaches) and it only produces hypotheses. This is not a faithful Bombe; the real machine tested rotor settings electrically with Welchman's diagonal board, not by decrypting whole messages in software. The no-self-encryption property (a property of the reflector, which also made Enigma weaker) is what makes the cheap filtering step possible.
