"""Phase 2 STUDENT STARTER: simplified, Bombe-inspired Enigma cryptanalysis.

Uses the historical Enigma I rotor wirings and Phase 1's *simplified* model:
all rings fixed at A, three rotors I/II/III, Reflector B, correct double-stepping.

Important historical distinction: this is a SOFTWARE TEACHING MODEL, not an
accurate electrical/emulation model of a Turing-Welchman Bombe. In particular
its full-stepping rotor core and partial plugboard propagation are pedagogical
choices. A returned stop is a HYPOTHESIS, not a proven complete Enigma key.

Complete TODOs 1-7. This depends on your COMPLETED Phase 1 starter module.

Run public tests:
    python -m unittest -v test_bombe_public_simplified.py

Examples in docstrings describe expected results and may fail until TODOs
have been completed. Python 3.10+; standard library only.
"""
from __future__ import annotations

from collections import Counter
from itertools import permutations, product

from enigma_starter_simplified import (
    ALPHABET, ROTOR_SPECS, REFLECTOR_B,
    Rotor, Reflector, make_machine,
)


def normalize(text: str) -> str:
    """Uppercase and keep ASCII A-Z only.

    >>> normalize('Weather report: 06:30!')
    'WEATHERREPORT'
    """
    if not isinstance(text, str):
        raise ValueError('Expected text')
    return ''.join(c for c in text.upper() if c in ALPHABET)


def crib_alignments(ciphertext: str, crib: str) -> list[int]:
    """Return zero-based crib offsets without a same-letter collision.

    >>> crib_alignments('QAXD', 'AB')
    [0, 2]
    >>> crib_alignments('AXYZ', 'A')
    [1, 2, 3]
    """
    ciphertext, crib = normalize(ciphertext), normalize(crib)
    if not crib:
        return []
    return [
        offset
        for offset in range(len(ciphertext) - len(crib) + 1)
        if all(p != c for p, c in zip(crib, ciphertext[offset:offset + len(crib)]))
    ]


class CribMenu:
    """A crib aligned against intercepted ciphertext, stored as letter edges.

    Each edge is (absolute_message_index, plaintext_letter, ciphertext_letter).
    The graph links plaintext and ciphertext letters, but edge labels preserve
    message position because each position has a DIFFERENT rotor permutation.

    >>> m = CribMenu('QAZB', 'HI', 1)
    >>> m.edges
    ((1, 'H', 'A'), (2, 'I', 'Z'))
    """
    def __init__(self, ciphertext: str, crib: str, offset: int):
        self._ciphertext = normalize(ciphertext)
        self._crib = normalize(crib)
        if not self._crib:
            raise ValueError('Crib must contain letters')
        if not isinstance(offset, int) or offset not in crib_alignments(self._ciphertext, self._crib):
            raise ValueError('Offset out of bounds or self-encryption collision')
        self._offset = offset
        self._edges = tuple((offset+j, p, c)
                            for j, (p, c) in enumerate(zip(self._crib, self._ciphertext[offset:offset+len(self._crib)])))

    @property
    def offset(self) -> int:
        return self._offset

    @property
    def edges(self) -> tuple[tuple[int, str, str], ...]:
        return self._edges

    @property
    def crib(self) -> str:
        return self._crib

    def degrees(self) -> dict[str, int]:
        """Count incident edges; a repeated letter may make a useful test letter."""
        counts = Counter()
        for _index_, plain, cipher in self._edges:
            counts[plain] += 1
            counts[cipher] += 1
        return dict(counts)

    def suggested_test_letter(self) -> str:
        """Choose a frequently occurring letter in the menu (ties alphabetical)."""
        degrees = self.degrees()
        # highest degree first; alphabetical order breaks ties
        return min(degrees, key=lambda letter: (-degrees[letter], letter))


def _core_tables(order: tuple[str, str, str], positions: str, last_index: int) -> list[tuple[int, ...]]:
    """Compute electrical core permutation for *every* absolute message index.

    No plugboard. Rotor stepping occurs once BEFORE each table is sampled.
    It reuses Phase 1's public Rotor interface, not private machine fields.
    """
    rotors = []
    for name, letter in zip(order, positions.upper()):
        wiring, notch = ROTOR_SPECS[name]
        rotors.append(Rotor(name, wiring, notch, position=letter))
    left, middle, right = rotors
    reflector = Reflector(REFLECTOR_B)
    tables = []
    for _ in range(last_index + 1):
        # read both notch states BEFORE moving anything (double-step rule)
        right_at_notch, middle_at_notch = right.at_notch, middle.at_notch
        if middle_at_notch:
            left.advance()
        if right_at_notch or middle_at_notch:
            middle.advance()
        right.advance()
        table = []
        for x in range(26):
            y = right.forward(x)
            y = middle.forward(y)
            y = left.forward(y)
            y = reflector.reflect(y)
            y = left.backward(y)
            y = middle.backward(y)
            y = right.backward(y)
            table.append(y)
        tables.append(tuple(table))
    return tables


def _assign(mapping: dict[str, str], a: str, b: str) -> bool:
    """Try to extend an involution with a <-> b; raise on contradiction."""
    if mapping.get(a, b) != b or mapping.get(b, a) != a:
        raise ValueError('Contradictory plugboard assignment')
    changed = (a not in mapping or b not in mapping)
    mapping[a] = b
    mapping[b] = a
    return changed


def _pair_count(mapping: dict[str, str]) -> int:
    return sum(a < b for a, b in mapping.items())


class BombeSimulator:
    """Search rotor settings and propagate crib-derived plugboard constraints.

    Core search is exhaustive only when the plugboard is disabled. The
    Bombe-inspired method tests ONE guessed plugboard partner for a letter in
    the menu and propagates deductions; it does NOT search every still-unknown
    plugboard connection. Therefore 'stops' are *partial* hypotheses.
    """
    def __init__(self, ciphertext: str, crib: str):
        self._ciphertext = normalize(ciphertext)
        self._crib = normalize(crib)
        if not self._crib:
            raise ValueError('Crib must contain at least one letter')

    @property
    def ciphertext(self) -> str:
        return self._ciphertext

    @property
    def crib(self) -> str:
        return self._crib

    def alignments(self) -> list[int]:
        return crib_alignments(self._ciphertext, self._crib)

    def menu(self, offset: int) -> CribMenu:
        return CribMenu(self._ciphertext, self._crib, offset)

    def search_no_plugboard(self, orders=None, offsets=None, positions=None) -> list[tuple[tuple[str, str, str], str, int]]:
        """Exhaustive exact search for a DISABLED plugboard.

        Returns ALL matches as (order, initial windows, crib offset), sorted
        in order of exploration. Candidates can be nonunique for short cribs.

        >>> c = make_machine(positions='ABC').process_text('HELLOWORLD')
        >>> ('I', 'II', 'III'), 'ABC', 0  # doctest: +SKIP
        """
        if orders is None:
            orders = list(permutations(ROTOR_SPECS, 3))
        if offsets is None:
            offsets = self.alignments()
        if positions is None:
            positions = (''.join(p) for p in product(ALPHABET, repeat=3))
        valid_offsets = set(self.alignments())
        offsets = [o for o in offsets if o in valid_offsets]  # drop collisions
        orders = [tuple(o) for o in orders]
        positions = list(positions)
        matches = []
        if not offsets:
            return matches
        end = max(offsets) + len(self._crib)
        for order in orders:
            for windows in positions:
                # A FRESH machine for every trial; it starts at message index 0
                # because earlier letters have already stepped the rotors.
                machine = make_machine(positions=windows, order=order, pairs=())
                decoded = machine.process_text(self._ciphertext[:end])
                for offset in offsets:
                    if decoded[offset:offset + len(self._crib)] == self._crib:
                        matches.append((order, windows.upper(), offset))
        return matches

    def propagate(self, menu: CribMenu, order: tuple[str, str, str], positions: str,
                  test_letter: str, guessed_partner: str, max_pairs: int = 10) -> dict:
        """Propagate one hypothesis S(test_letter)=guessed_partner across menu edges.

        At index i, S(C_i) = R_i(S(P_i)). A deduced S(x)=y *also* requires
        S(y)=x (reciprocal plugboard). Return partial mapping and checked-edge
        counts; raise ValueError for contradiction or too many pairs.

        An unvisited edge remains UNCHECKED; a success is a *possible* stop,
        not proof that a complete plugboard consistent with the crib exists.
        """
        if test_letter not in ALPHABET or len(test_letter) != 1 \
                or guessed_partner not in ALPHABET or len(guessed_partner) != 1:
            raise ValueError('Test letter and partner must each be one letter A-Z')
        last_index = menu.offset + len(menu.crib) - 1
        tables = _core_tables(tuple(order), positions, last_index)
        mapping: dict[str, str] = {}

        def assign(a: str, b: str) -> bool:
            changed = _assign(mapping, a, b)
            if _pair_count(mapping) > max_pairs:
                raise ValueError('Too many plugboard pairs')
            return changed

        assign(test_letter, guessed_partner)
        changed = True
        while changed:
            changed = False
            for i, plain, cipher in menu.edges:
                core = tables[i]
                # S(C_i) = R_i(S(P_i)); R_i is an involution so it also works backwards
                if plain in mapping:
                    changed |= assign(cipher, ALPHABET[core[ALPHABET.index(mapping[plain])]])
                if cipher in mapping:
                    changed |= assign(plain, ALPHABET[core[ALPHABET.index(mapping[cipher])]])
        checked = sum(1 for _i, plain, cipher in menu.edges
                      if plain in mapping and cipher in mapping)
        pairs = tuple(sorted(a + b for a, b in mapping.items() if a < b))
        fixed = tuple(sorted(a for a, b in mapping.items() if a == b))
        return {
            'order': tuple(order),
            'positions': positions.upper(),
            'test_letter': test_letter,
            'guessed_partner': guessed_partner,
            'mapping': dict(sorted(mapping.items())),
            'pairs': pairs,
            'fixed': fixed,
            'checked_edges': checked,
            'unresolved_edges': len(menu.edges) - checked,
        }

    def run_menu(self, menu: CribMenu, order: tuple[str, str, str],
                 positions_to_try, test_letter: str | None = None,
                 partners: str = ALPHABET, max_pairs: int = 10) -> list[dict]:
        """Generate partial Bombe-inspired stops for the supplied rotor candidates.

        Recommended initial exercise: supply 2-5 possible initial windows, NOT
        all 17,576. The optional partner list enables a classroom hypothesis.
        """
        if test_letter is None:
            test_letter = menu.suggested_test_letter()
        stops = []
        for positions in positions_to_try:
            for partner in partners:
                try:
                    info = self.propagate(menu, order, positions, test_letter, partner, max_pairs)
                except ValueError:
                    continue  # contradiction (or too many cables): hypothesis is impossible
                stops.append(info)  # a PARTIAL stop, not a proven complete key
        return stops


class CandidateChecker:
    """Verify FULL candidate configurations using the completed Phase 1 Enigma.

    A Bombe stop usually has only PARTIAL plugboard wiring; this checker
    requires a full hypothesized set of pairs before a conclusive crib test.
    """
    def __init__(self, ciphertext: str, crib: str, offset: int):
        self.menu = CribMenu(ciphertext, crib, offset)
        self._ciphertext = normalize(ciphertext)

    def check(self, order: tuple[str, str, str], positions: str, pairs=()) -> dict:
        machine = make_machine(positions=positions, pairs=tuple(pairs), order=tuple(order))
        plaintext = machine.process_text(self._ciphertext)
        start = self.menu.offset
        window = plaintext[start:start + len(self.menu.crib)]
        return {
            'order': tuple(order),
            'positions': positions.upper(),
            'pairs': tuple(pairs),
            'offset': start,
            'plaintext': plaintext,
            'crib_window': window,
            'matches_crib': window == self.menu.crib,
        }


def main():
    """Run the classroom exercise after completing the TODO methods."""
    ciphertext = 'CLLRHUOGSYSDBJNMEBPBEVSGHYBSB'
    attack = BombeSimulator(ciphertext, 'WETTERVORHERSAGE')
    print('Phase 2 classroom intercept (synthetic data)')
    print('Ciphertext:', ciphertext)
    print('Plausible alignments:', attack.alignments())
    print('Use search_no_plugboard to recover all matching rotor positions.')


if __name__ == '__main__':
    main()
