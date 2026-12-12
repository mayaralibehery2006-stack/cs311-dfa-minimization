"""Deterministic finite automata: representation and basic operations.

A DFA is stored as a plain dictionary so it can be printed, saved and
compared easily:

    {
        "states":       {"q0", "q1", "q2"},
        "alphabet":     {"0", "1"},
        "transitions":  {("q0", "0"): "q1", ...},
        "start":        "q0",
        "accepting":    {"q2"},
    }
"""


def make_dfa(states, alphabet, transitions, start, accepting):
    """Build and validate a DFA.

    Raises ValueError if a transition is missing or points at an unknown
    state, which keeps every later algorithm safe.
    """
    states = set(states)
    alphabet = set(alphabet)
    accepting = set(accepting)

    if start not in states:
        raise ValueError("start state %r is not in the state set" % (start,))
    if not accepting <= states:
        raise ValueError("accepting states must be a subset of the states")

    for state in states:
        for symbol in alphabet:
            key = (state, symbol)
            if key not in transitions:
                raise ValueError("missing transition for state %r on %r" % (state, symbol))
            if transitions[key] not in states:
                raise ValueError("transition %r goes to unknown state %r" % (key, transitions[key]))

    return {
        "states": states,
        "alphabet": alphabet,
        "transitions": dict(transitions),
        "start": start,
        "accepting": accepting,
    }


def reachable_states(dfa):
    """Return the states reachable from the start state (depth-first search)."""
    seen = {dfa["start"]}
    stack = [dfa["start"]]
    while stack:
        state = stack.pop()
        for symbol in dfa["alphabet"]:
            nxt = dfa["transitions"][(state, symbol)]
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return seen


def remove_unreachable(dfa):
    """Drop states that can never be entered; they cannot affect the language."""
    live = reachable_states(dfa)
    return {
        "states": set(live),
        "alphabet": set(dfa["alphabet"]),
        "transitions": {
            key: value
            for key, value in dfa["transitions"].items()
            if key[0] in live
        },
        "start": dfa["start"],
        "accepting": set(dfa["accepting"]) & live,
    }


def run(dfa, word):
    """Return True if the DFA accepts `word`, False otherwise."""
    state = dfa["start"]
    for symbol in word:
        if symbol not in dfa["alphabet"]:
            raise ValueError("symbol %r is not in the alphabet" % (symbol,))
        state = dfa["transitions"][(state, symbol)]
    return state in dfa["accepting"]


def same_language(a, b):
    """Decide whether two DFAs accept exactly the same language.

    Uses the product construction: run both machines in parallel and look for
    a reachable pair where one accepts and the other does not.  If no such
    pair is reachable the languages are identical.
    """
    start = (a["start"], b["start"])
    seen = {start}
    stack = [start]
    while stack:
        p, q = stack.pop()
        if (p in a["accepting"]) != (q in b["accepting"]):
            return False
        for symbol in a["alphabet"]:
            pair = (a["transitions"][(p, symbol)], b["transitions"][(q, symbol)])
            if pair not in seen:
                seen.add(pair)
                stack.append(pair)
    return True
