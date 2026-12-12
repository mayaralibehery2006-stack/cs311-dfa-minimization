# DFA Minimisation — an implementation of Hopcroft's algorithm

CS311 (Introduction to Theoretical Computer Science) — individual final project, Phase 2.

## The paper

> J. Hopcroft, **"An n log n algorithm for minimizing states in a finite automaton"**,
> in *Theory of Machines and Computations* (Z. Kohavi and A. Paz, eds.),
> Academic Press, 1971, pp. 189–196.

DOI: [10.1016/B978-0-12-417750-5.50022-1](https://doi.org/10.1016/B978-0-12-417750-5.50022-1)

## What the algorithm does

Every deterministic finite automaton (DFA) has a unique smallest equivalent
automaton: the one whose states are the equivalence classes of states that
cannot be told apart by any input string. Hopcroft's algorithm finds those
classes by partition refinement:

1. Start with the coarsest partition that is already correct: accepting states
   in one block, non-accepting states in another.
2. Keep a work list of blocks to use as splitters. For a splitter `S` and a
   symbol `a`, split every block `B` into the states that move into `S` on `a`
   and the states that do not.
3. When a block splits, only the smaller half needs to be added to the work
   list, which is what gives the n log n bound instead of n squared.
4. When the work list is empty, every block is an equivalence class. The
   quotient automaton, one state per block, is the minimal DFA.

## Project structure

```
cs311-project/
├── src/
│   ├── dfa.py          # DFA representation, validation, simulation, equivalence check
│   ├── hopcroft.py     # the partition-refinement algorithm (the paper's method)
│   └── main.py         # command-line demo
├── tests/
│   └── test_hopcroft.py
├── samples/
│   └── machine.json    # a DFA in the JSON format the CLI accepts
├── requirements.txt
└── README.md
```

## How to run

No third-party packages are needed: Python 3.8+ and the standard library only.

```bash
# built-in demo machine
python src/main.py

# a machine loaded from JSON
python src/main.py samples/machine.json

# the test suite
python -m unittest discover -s tests -v
```

## Sample input and output

The demo machine accepts binary strings that end in 1, but it also carries an
unreachable state q3, so it has four states where two are enough.

Input (in code):

```python
make_dfa(
    states={"q0", "q1", "q2", "q3"},
    alphabet={"0", "1"},
    transitions={("q0", "0"): "q1", ("q0", "1"): "q2",
                 ("q1", "0"): "q1", ("q1", "1"): "q2",
                 ("q2", "0"): "q1", ("q2", "1"): "q2",
                 ("q3", "0"): "q3", ("q3", "1"): "q3"},
    start="q0",
    accepting={"q2"},
)
```

Output of `python src/main.py`:

```
original : 4 states ['q0', 'q1', 'q2', 'q3'], start q0, accepting ['q2']
minimal  : 2 states ['B0', 'B1'], start B1, accepting ['B0']
same language? True
  ''     -> original False minimal False
  '0'    -> original False minimal False
  '1'    -> original True  minimal True
  '100'  -> original False minimal False
  '001'  -> original True  minimal True
```

The JSON sample in `samples/machine.json` has five states and is already
minimal, so the output keeps five:

```
original : 5 states ['q0', 'q1', 'q2', 'q3', 'q4'], start q0, accepting ['q3']
minimal  : 5 states ['B0', 'B1', 'B2', 'B3', 'B4'], start B3, accepting ['B0']
same language? True
```

## Tests

`python -m unittest discover -s tests -v` runs ten tests:

- the automaton is validated (a missing transition raises ValueError);
- run accepts and rejects the expected words;
- unreachable states are dropped;
- a redundant state is removed from the four-state example;
- an all-accepting machine and a machine with no accepting state each collapse
  to a single state;
- an already-minimal machine keeps its size, and minimising twice changes
  nothing, so the result really is minimal;
- on 200 random machines the minimised automaton accepts exactly the same
  language as the original, checked with the product construction in
  dfa.same_language.

## Simplifications and differences from the paper

- Complete DFAs only. The paper works with partial transition functions; this
  implementation requires a total transition function and raises ValueError
  otherwise. A partial DFA can be completed by adding one non-accepting sink
  state, which is the usual textbook reduction.
- Unreachable states are removed first with a depth-first search. The paper's
  complexity analysis assumes they are already gone.
- The work list uses the smaller half, which is the standard implementation of
  the paper's idea and gives the O(n log n) behaviour in practice; the
  implementation is not instrumented to prove the bound asymptotically.
- State names are synthetic (B0, B1, ...) rather than the original names,
  because a state of the result is a set of original states.
- The implementation is written for readability, not for the fastest constant
  factor: the inner loop scans whole blocks rather than maintaining the inverse
  transition table the paper uses.

## Reference

J. Hopcroft, "An n log n algorithm for minimizing states in a finite automaton",
Theory of Machines and Computations, Academic Press, 1971, pp. 189-196.
DOI: 10.1016/B978-0-12-417750-5.50022-1
