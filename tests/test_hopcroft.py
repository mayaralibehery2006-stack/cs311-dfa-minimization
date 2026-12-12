"""Tests for the DFA minimiser.

Run with:  python -m unittest discover -s tests -v
"""

import os
import random
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from dfa import make_dfa, run, same_language, reachable_states  # noqa: E402
from hopcroft import hopcroft_minimize  # noqa: E402


def ends_with_one():
    """Accepts binary strings that end in 1. Has one redundant state (q3)."""
    return make_dfa(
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


class TestBasics(unittest.TestCase):

    def test_rejects_missing_transition(self):
        with self.assertRaises(ValueError):
            make_dfa({"a", "b"}, {"0"}, {("a", "0"): "b"}, "a", {"b"})

    def test_run_accepts_and_rejects(self):
        dfa = ends_with_one()
        self.assertTrue(run(dfa, "001"))
        self.assertTrue(run(dfa, "1"))
        self.assertFalse(run(dfa, "100"))
        self.assertFalse(run(dfa, ""))

    def test_reachable_states(self):
        self.assertEqual(reachable_states(ends_with_one()), {"q0", "q1", "q2"})


class TestMinimisation(unittest.TestCase):

    def test_removes_redundant_state(self):
        dfa = ends_with_one()
        minimal = hopcroft_minimize(dfa)
        self.assertEqual(len(minimal["states"]), 2)
        self.assertTrue(same_language(dfa, minimal))

    def test_all_states_accepting_collapses_to_one(self):
        dfa = make_dfa(
            states={"a", "b"},
            alphabet={"0", "1"},
            transitions={("a", "0"): "b", ("a", "1"): "a",
                         ("b", "0"): "b", ("b", "1"): "a"},
            start="a",
            accepting={"a", "b"},
        )
        self.assertEqual(len(hopcroft_minimize(dfa)["states"]), 1)

    def test_no_accepting_state_collapses_to_one(self):
        dfa = make_dfa(
            states={"a", "b"},
            alphabet={"0"},
            transitions={("a", "0"): "b", ("b", "0"): "a"},
            start="a",
            accepting=set(),
        )
        self.assertEqual(len(hopcroft_minimize(dfa)["states"]), 1)

    def test_already_minimal_is_unchanged_in_size(self):
        dfa = make_dfa(
            states={"even", "odd"},
            alphabet={"0", "1"},
            transitions={("even", "0"): "even", ("even", "1"): "odd",
                         ("odd", "0"): "even", ("odd", "1"): "odd"},
            start="even",
            accepting={"odd"},
        )
        self.assertEqual(len(hopcroft_minimize(dfa)["states"]), 2)

    def test_minimisation_is_idempotent(self):
        once = hopcroft_minimize(ends_with_one())
        twice = hopcroft_minimize(once)
        self.assertEqual(len(once["states"]), len(twice["states"]))

    def test_language_is_preserved_on_random_machines(self):
        rng = random.Random(20261212)
        for _ in range(200):
            size = rng.randint(1, 7)
            states = ["s%d" % i for i in range(size)]
            alphabet = ["0", "1"]
            transitions = {(s, a): rng.choice(states) for s in states for a in alphabet}
            accepting = {s for s in states if rng.random() < 0.5}
            dfa = make_dfa(states, alphabet, transitions, states[0], accepting)
            minimal = hopcroft_minimize(dfa)
            self.assertTrue(same_language(dfa, minimal))
            self.assertLessEqual(len(minimal["states"]), len(dfa["states"]))

    def test_result_is_itself_minimal(self):
        rng = random.Random(7)
        for _ in range(100):
            size = rng.randint(2, 6)
            states = ["s%d" % i for i in range(size)]
            transitions = {(s, a): rng.choice(states) for s in states for a in ["0", "1"]}
            accepting = {s for s in states if rng.random() < 0.4}
            dfa = make_dfa(states, ["0", "1"], transitions, states[0], accepting)
            once = hopcroft_minimize(dfa)
            twice = hopcroft_minimize(once)
            self.assertEqual(len(once["states"]), len(twice["states"]))


if __name__ == "__main__":
    unittest.main()
