"""Part A: classical ciphers (Caesar, monoalphabetic substitution, Vigenere).

Convention (same as the Enigma part): letters are uppercased, and any
non-letter character passes through unchanged. For Vigenere the keyword only
advances when a letter is processed.

>>> caesar_encrypt("HELLO", 3)
'KHOOR'
>>> caesar_encrypt("Hello, World!", 26)
'HELLO, WORLD!'
>>> caesar_decrypt("KHOOR", 3)
'HELLO'
>>> substitute("HELLO", "QWERTYUIOPASDFGHJKLZXCVBNM")
'ITSSG'
>>> substitute_decrypt("ITSSG", "QWERTYUIOPASDFGHJKLZXCVBNM")
'HELLO'
>>> vigenere_encrypt("HELLO", "KEY")
'RIJVS'
>>> vigenere_decrypt("RIJVS", "KEY")
'HELLO'
"""

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def caesar_encrypt(message, shift):
    """Shift every letter forward by ``shift`` (mod 26); keep non-letters."""
    out = []
    for ch in message.upper():
        if ch in ALPHABET:
            out.append(ALPHABET[(ALPHABET.index(ch) + shift) % 26])
        else:
            out.append(ch)
    return "".join(out)


def caesar_decrypt(message, shift):
    """Inverse of :func:`caesar_encrypt`."""
    return caesar_encrypt(message, -shift)


def _check_alphabet(cipher_alphabet):
    if len(cipher_alphabet) != 26 or set(cipher_alphabet.upper()) != set(ALPHABET):
        raise ValueError("Cipher alphabet must be a permutation of A-Z")


def substitute(message, cipher_alphabet):
    """Monoalphabetic substitution: plaintext letter i -> cipher_alphabet[i]."""
    _check_alphabet(cipher_alphabet)
    table = dict(zip(ALPHABET, cipher_alphabet.upper()))
    return "".join(table.get(ch, ch) for ch in message.upper())


def substitute_decrypt(message, cipher_alphabet):
    """Inverse substitution: map each cipher letter back to the plain letter."""
    _check_alphabet(cipher_alphabet)
    table = dict(zip(cipher_alphabet.upper(), ALPHABET))
    return "".join(table.get(ch, ch) for ch in message.upper())


def _vigenere(message, key, sign):
    shifts = [ALPHABET.index(k) for k in key.upper() if k in ALPHABET]
    if not shifts:
        raise ValueError("Key must contain at least one letter")
    out, j = [], 0
    for ch in message.upper():
        if ch in ALPHABET:
            out.append(ALPHABET[(ALPHABET.index(ch) + sign * shifts[j % len(shifts)]) % 26])
            j += 1  # advance the key only for letters
        else:
            out.append(ch)
    return "".join(out)


def vigenere_encrypt(message, key):
    """Encrypt with a repeating keyword (A=0 ... Z=25)."""
    return _vigenere(message, key, +1)


def vigenere_decrypt(message, key):
    """Decrypt with the same keyword."""
    return _vigenere(message, key, -1)


if __name__ == "__main__":
    import doctest
    print(doctest.testmod())
