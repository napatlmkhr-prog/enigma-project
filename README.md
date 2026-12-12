# Text-Based Enigma I Simulator (Phase 1, simplified)

A three-rotor Enigma I simulator in pure Python (3.10+, standard library only).
Historical rotors I, II, III, reflector B, a plugboard and correct double-stepping.

## Files
| File | Purpose |
|---|---|
| `enigma.py` | The simulator (Plugboard, Rotor, Reflector, EnigmaMachine, `make_machine`, CLI) |
| `classical_ciphers.py` | Part A: Caesar, substitution and Vigenère functions |
| `test_enigma_student.py` | My 13 unit tests |
| `REFLECTION.md` / `.docx` | Written answers for Parts A–E |

## Run
```
$ python enigma.py
Starting windows [AAA]: AAA
Plugboard pairs (e.g. AB CD):
Message: HELLOWORLD
Output: ILBDAAMTAZ
Final windows: AAK
```
Decrypt by running again with the **same** starting windows and plugboard and the
ciphertext as the message (a fresh machine each time).

## Test
```
python -m doctest enigma.py classical_ciphers.py
python -m unittest -v test_enigma_student.py
```
(`test_enigma_public_simplified.py` imports `enigma_starter_simplified`; to run it
against this solution, copy `enigma.py` to that name first.)

## Design
`EnigmaMachine` owns the stepping order and signal path and delegates single
substitutions to `Plugboard`, three `Rotor`s and a `Reflector`. Signal path:
plugboard → right → middle → left → reflector → left → middle → right → plugboard.

## Limitations (deliberate)
* All ring settings are fixed at A; there is no ring-setting option.
* Only rotors I–III and reflector B; no rotors IV/V, no other reflectors.
* Input is uppercased; spaces, digits and punctuation are discarded (and do not step rotors).
  Historical message procedure, GUI, networking and codebreaking are out of scope.

## Phase 2: Bombe-inspired crib search
| File | Purpose |
|---|---|
| `bombe_starter_simplified.py` | Completed TODO 1-7: crib alignments, crib menu, no-plugboard search, rotor tables, constraint propagation, guided stops, candidate checker |
| `test_bombe_public_simplified.py` | Instructor's 8 public tests (unchanged) |
| `test_bombe_student.py` | My 6 additional tests |
| `REPORT_PHASE2.md` | Written answers (Parts A-D) and results report |
| `phase2_intercepts_simplified.txt` | The two synthetic classroom intercepts |

```
python -m doctest bombe_starter_simplified.py
python -m unittest -v test_bombe_public_simplified.py test_bombe_student.py
```
Results: Intercept A is I-II-III at windows `MCK`, offset 0 (`WETTERVORHERSAGEFOLGTAMMORGEN`); Intercept B is windows `PRA` with pairs `AT EN RS`.
These are classroom exercises, not a faithful simulation of the Turing-Welchman Bombe.
