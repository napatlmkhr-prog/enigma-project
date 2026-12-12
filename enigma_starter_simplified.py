"""Compatibility shim so the instructor's public tests run against my solution.

test_enigma_public_simplified.py imports enigma_starter_simplified; this file
simply re-exports everything from enigma.py (the completed simulator).
"""
from enigma import *  # noqa: F401,F403
from enigma import ALPHABET, REFLECTOR_B, ROTOR_SPECS, Plugboard, Reflector, Rotor, make_machine  # noqa: F401
