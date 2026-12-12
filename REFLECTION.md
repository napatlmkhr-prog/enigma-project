# Enigma Project, Phase 1: Written Answers

## Part A: From Caesar to Vigenère

**A1.1** HELLO = 7, 4, 11, 11, 14. Add 3: 10, 7, 14, 14, 17 → **KHOOR**.

**A1.2** See `caesar_encrypt` in `classical_ciphers.py`. Shift 26 gives (x + 26) mod 26 = x, so every letter is unchanged (checked by a doctest).

**A1.3** There are only 25 useful keys (0 and 26 do nothing), so an attacker can try them all and read the one line that looks like language. The key space is tiny and the "meaningful text" test is easy.

**A2.1** H→I, E→T, L→S, L→S, O→G → **ITSSG**.

**A2.2** `substitute(message, cipher_alphabet)` and `substitute_decrypt(...)` (inverse table) in `classical_ciphers.py`.

**A2.3** Letter frequencies (E, T, A… still dominate), repeated letters/double letters (LL → SS), word lengths and spaces, common short words (THE, AND), common endings and digraphs (TH, ING). Each plaintext letter always gives the same ciphertext letter, so these patterns survive.

**A3.1** KEY = 10, 4, 24. H(7)+10 = 17 = R; E(4)+4 = 8 = I; L(11)+24 = 35 mod 26 = 9 = J; L(11)+10 = 21 = V; O(14)+4 = 18 = S → **RIJVS**. Decrypting: 17−10 = 7 H; 8−4 = 4 E; 9−24 = −15 mod 26 = 11 L; 21−10 = 11 L; 18−4 = 14 O → HELLO. ✔

**A3.2** `vigenere_encrypt` / `vigenere_decrypt`; the key index advances only for letters.

**A3.3** A short keyword repeats, so letters at distance equal to a multiple of the key length use the same shift. That gives repeated ciphertext patterns (Kasiski) and lets us split the text into key-length Caesar ciphers. A random key as long as the message that is never reused has no period and no such structure.

**A4.1** At any one position the cipher still applies exactly one of 26 Caesar shifts (A–Z). A longer keyword gives more *different sequences* of shifts, but not more than 26 possible alphabets at a given position; it only lengthens the cycle.

## Part B: Enigma mechanics

**B1.1** A→B, B→A, C→D, D→C, E→E.

**B1.2** A→Y. Because the reflector is reciprocal, Y must map back to A.

**B2.1** forward(A) = **E**, forward(B) = **K**, backward(E) = **A**.

**B2.2** offset = 1: wiring[(0+1) % 26] = K = 10; 10 − 1 = 9 → **J**.

**B3 table (I–II–III, start ADU)**

| Event | Windows | What moved |
|---|---|---|
| Initially | ADU | none |
| Keypress 1 | **ADV** | only the right rotor (U is not its notch) |
| Keypress 2 | **AEW** | right was at its notch V, so middle moved D→E and right V→W |
| Keypress 3 | **BFX** | middle was at its notch E, so left moved A→B **and** the middle moved E→F; right W→X |

**B3.1** The middle rotor steps when the right rotor turns it over *and* when it is itself at its notch (because it carries the left rotor along). So on that sequence it moves on two consecutive keypresses (AEW → BFX), which is one extra step compared to a normal odometer.

**B3.2** An odometer only advances the next wheel when the previous one wraps around. Enigma's pawls act on notches at fixed letters, not at wrap-around, and the middle rotor can move itself. An odometer would give a longer cycle (26³) than the real machine (26 × 25 × 26 = 16,900).

**B4.1** The reflector never maps a letter to itself, and the signal comes back along a different path from the one it went out on, so the overall substitution is a permutation with no fixed point. (A letter A would have to be reflected as A to come back as A.)

**B4.2** The substitution alphabet at each keypress depends on the window positions at that moment. If the receiver starts elsewhere, the stepping sequence gives different permutations, so the result is garbage.

## Part C: The Imitation Game (2014)

Sources (all accessed 12 Dec 2026; the film is a drama, not a documentary):

- [S1] Wikipedia, "The Imitation Game", historical accuracy section: https://en.wikipedia.org/wiki/The_Imitation_Game
- [S2] Wikipedia, "Bombe": https://en.wikipedia.org/wiki/Bombe
- [S3] GCHQ, "Joan Clarke": https://www.gchq.gov.uk/information/joan-clarke
- [S4] GCHQ, "The Pyry Forest meeting": https://www.gchq.gov.uk/information/the-pyry-forest-meeting
- [S5] British Library, "Polish mathematicians and cracking the Enigma": https://www.bl.uk/stories/blogs/posts/polish-mathematicians-and-cracking-the-enigma
- [S6] GCHQ, "The bombing of Coventry in WWII": https://www.gchq.gov.uk/information/the-bombing-of-coventry-in-wwii
- [S7] Wikipedia, "Hut 6": https://en.wikipedia.org/wiki/Hut_6

**C1.** The Allies needed to read German military radio messages (including U-boat traffic) that were encrypted on Enigma machines, whose settings changed regularly. An *Enigma* is the machine the Germans used to encrypt and decrypt. A *Bombe* is an electromechanical machine built by the British to help the codebreakers find the daily Enigma settings by testing a guessed piece of plaintext against the ciphertext [S2]. It does not decrypt messages by itself; it narrows down possible settings.

**C2.** A crib is a guessed stretch of plaintext. The codebreakers align it with the ciphertext and use it to build a "menu" of letter pairings that is wired into the Bombe [S2]. Because Enigma never encrypts a letter to itself, any alignment in which the same letter appears in both the crib and the ciphertext at the same position is impossible and can be ruled out before using the machine [S2]. My `test_10` checks this property in the simulator.

**C3.** The film suggests that Turing worked alone and led the team that built the machine. According to [S1], he was not alone: Gordon Welchman made a major design contribution (the diagonal board, added in 1940 [S2]), which the film gives to Hugh Alexander, and Turing and colleagues jointly wrote to Churchill for resources. The British Bombe was built by the British Tabulating Machine Company at Letchworth under Harold Keen [S2]. Before 1939, Polish cryptanalysts Marian Rejewski, Jerzy Różycki and Henryk Zygalski had been breaking Enigma since 1932 and had built devices such as the cyclometer, Różycki's clock and Zygalski's sheets [S1, S5]. The Polish *bomba* was the first electromechanical device used to support cryptanalysis [S4]. In July 1939 they disclosed their results to British and French codebreakers and handed over copies of the Enigma machine [S5]; the British found them "much further forward" than themselves [S4]. The film leaves this out.

**C4.** Joan Clarke was recruited by Welchman, one of her Cambridge supervisors, and worked in Hut 8 with Turing for the rest of the war, where she became skilled at Banburismus, a statistical method that saved Bombe time [S3]. The film changes how she was recruited [S1]. Welchman set up and ran Hut 6 (until autumn 1943) [S7]. Wrens operated the Bombes: in 1941 Bletchley planned for about 70 Bombes run by some 700 Wrens [S2]. Other analysts, intercept operators and the engineers at Letchworth are rarely shown. The most underrepresented in the film are the Polish cryptanalysts, Welchman, Wren operators, and the Lorenz/Tunny work by Bill Tutte and Tommy Flowers, which is not mentioned [S1].

**C5.** Breaking one day's settings only gives the messages for that day, and these still had to be translated, analysed and judged. Warnings could be ambiguous. For example, before the Coventry raid, decrypts gave hints (an operation called MOONLIGHT SONATA, beam bearings), but they were mixed with conflicting signals and were not acted on in time [S6]. GCHQ calls the idea that Coventry was deliberately sacrificed to protect the secret "a widely spread myth" [S6].

**C6.** Two scenes that need fact-checking:

1. *Turing, the machine "Christopher", and the Menzies/Cairncross subplot.* The film names the machine after Turing's childhood friend. The first real Bombe was called "Victory" and was installed in Hut 1 in March 1940 [S2]. There are no records of Menzies and Turing interacting at Bletchley, and the Cairncross espionage subplot is described as invented [S1].
2. *The Hut 8 "which convoys to save" decision.* In the film, the codebreakers decide statistically which attacks to prevent. In reality, such decisions were made at much higher administrative levels, not by the codebreakers [S1]. (The film's character of Peter Hilton having a brother on a convoy is also invented [S1].)

**C7.** Both are elimination under constraint: a bug, or an impossible setting, is found by testing a hypothesis and discarding everything that leads to a contradiction (a failing assertion, or a letter that would encrypt to itself). Both reward small, systematic and repeatable experiments, and both need you to be able to say what you expected before you look at the result.

## Part D: Design

**D1.1** A list can be modified by the caller (`board.pairs.append("XY")`), silently changing or breaking the object's invariants. Return an immutable tuple (a copy of the validated pairs).

**D1.2** `position` is a validated, readable and writable value; `advance()` is an *action* with a rule (wrap Z→A). Making all attributes public would let callers store invalid values (e.g. position 99) and break invariants such as "the forward and reverse tables are inverses".

**D2.1** `EnigmaMachine`, because stepping depends on the notch state of *several* rotors (middle depends on right and middle, left on middle) and must be read before moving. A rotor only knows itself; if it coordinated its neighbours, it would need references to them and duplicate the rule three times.

**D2.2** Changes: the three rotor positions. Fixed: wirings and inverse tables, notches, reflector mapping, plugboard mapping and pairs, rotor order.

**D2.3**

| Class | Invariant | Preserved by |
|---|---|---|
| Plugboard | mapping is an involution, ≤ 10 distinct pairs | validation in `__init__`; `pairs` returns a tuple |
| Rotor | `_position` ∈ 0..25 and `_reverse` is the inverse of `_forward` | `position` setter; `advance()` uses `% 26` |
| Reflector | `m[m[i]] == i` and `m[i] != i` | validation in `__init__` |
| EnigmaMachine | three distinct rotors | duplicate check in `__init__`; `set_positions` validates all three first |

## Part E: Implementation and tests

**E2.1** Encrypting advances the rotors. If the same machine is reused for decryption it starts from the *final* positions and not the original ones, so the test would fail (or would hide a bug if the machine were reset by accident). `test_09` shows this explicitly.

**E2.2** A round trip only proves that the machine is reciprocal, which is true even for wrong wirings. Possible bugs: wrong rotor wiring or notch, wrong offset formula, stepping after rather than before encryption, wrong double-step rule, wrong reflector or rotor order, or the plugboard applied on only one side. Reference vectors check the actual permutation.

**Testing summary:** 13 tests in `test_enigma_student.py` plus the provided 9 public tests and all doctests pass.
