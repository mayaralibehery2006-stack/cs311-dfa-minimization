"""Command-line demo for the Hopcroft DFA minimiser.

Usage:
    python src/main.py                     # run the built-in sample machine
    python src/main.py samples/machine.json # read a machine from a JSON file
"""

import json
import sys

from dfa import make_dfa, run, same_language
from hopcroft import hopcroft_minimize


def load_machine(path):
    """Read a DFA from a JSON file (see samples/machine.json for the format)."""
    with open(path, "r", encoding="utf-8") as handle:
        raw = json.load(handle)
    transitions = {tuple(key.split("|")): value for key, value in raw["transitions"].items()}
    return make_dfa(raw["states"], raw["alphabet"], transitions, raw["start"], raw["accepting"])


def describe(dfa):
    """Return a short human-readable summary of a DFA."""
    return "%d states %s, start %s, accepting %s" % (
        len(dfa["states"]),
        sorted(dfa["states"]),
        dfa["start"],
        sorted(dfa["accepting"]) or "-",
    )


def demo():
    dfa = make_dfa(
        states={"q0", "q1", "q2", "q3"},
        alphabet={"0", "1"},
        transitions={
            ("q0", "0"): "q1", ("q0", "1"): "q2",
            ("q1", "0"): "q1", ("q1", "1"): "q2",
            ("q2", "0"): "q1", ("q2", "1"): "q2",
            ("q3", "0"): "q3", ("q3", "1"): "q3",
        },
        start="q0",
        accepting={"q2"},
    )
    print("original :", describe(dfa))
    minimal = hopcroft_minimize(dfa)
    print("minimal  :", describe(minimal))
    print("same language?", same_language(dfa, minimal))
    for word in ["", "0", "1", "100", "001"]:
        print("  %-6r -> original %-5s minimal %s" % (word, run(dfa, word), run(minimal, word)))


def main(argv):
    if len(argv) > 1:
        dfa = load_machine(argv[1])
        print("original :", describe(dfa))
        minimal = hopcroft_minimize(dfa)
        print("minimal  :", describe(minimal))
        print("same language?", same_language(dfa, minimal))
    else:
        demo()


if __name__ == "__main__":
    main(sys.argv)
