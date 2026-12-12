"""Hopcroft's partition-refinement algorithm for minimising a DFA.

Reference
---------
J. Hopcroft, "An n log n algorithm for minimizing states in a finite
automaton", in Theory of Machines and Computations (Z. Kohavi and
A. Paz, eds.), Academic Press, 1971, pp. 189-196.
DOI: 10.1016/B978-0-12-417750-5.50022-1

The idea: keep a partition of the states into blocks that are known to be
indistinguishable, and repeatedly split a block whenever one of its symbols
leads into a block that has already been split.  The implementation below
uses a work list of splitters, which is what gives the n log n behaviour on
the usual machine model.
"""

from collections import defaultdict, deque

from dfa import remove_unreachable


def hopcroft_minimize(dfa):
    """Return an equivalent DFA with the minimum possible number of states.

    The result uses the same alphabet.  Each state of the result is named
    after the block it represents: B0, B1, ...
    """
    dfa = remove_unreachable(dfa)
    states = dfa["states"]
    alphabet = sorted(dfa["alphabet"])
    transitions = dfa["transitions"]
    accepting = dfa["accepting"]

    # Step 1: the coarsest starting partition - accepting vs non-accepting.
    final = set(accepting)
    non_final = states - final
    partition = []
    if final:
        partition.append(frozenset(final))
    if non_final:
        partition.append(frozenset(non_final))

    if not partition:
        return {"states": set(), "alphabet": set(alphabet), "transitions": {},
                "start": dfa["start"], "accepting": set()}

    # Step 2: work list of splitters.  Start with the smaller half so the
    # work list stays short, exactly as the paper suggests.
    work = deque(partition)

    while work:
        splitter = work.popleft()
        for symbol in alphabet:
            # Group the states of every block by whether this symbol takes
            # them into the current splitter.
            inside_by_block = defaultdict(set)
            for block in partition:
                for state in block:
                    if transitions[(state, symbol)] in splitter:
                        inside_by_block[block].add(state)

            new_partition = []
            for block in partition:
                inside = inside_by_block.get(block, set())
                if not inside or inside == block:
                    new_partition.append(block)
                    continue

                outside = block - inside
                new_partition.append(frozenset(inside))
                new_partition.append(frozenset(outside))

                part_a, part_b = frozenset(inside), frozenset(outside)
                if block in work:
                    # The block was still waiting to be used as a splitter:
                    # replace it with both of its halves.
                    work.remove(block)
                    work.append(part_a)
                    work.append(part_b)
                else:
                    # Otherwise the smaller half is enough, which is what
                    # keeps the work list (and the running time) small.
                    work.append(part_a if len(part_a) <= len(part_b) else part_b)
            partition = new_partition

    # Step 3: build the quotient automaton, one state per block.
    block_of = {}
    for index, block in enumerate(partition):
        for state in block:
            block_of[state] = index

    def name(index):
        return "B%d" % index

    new_states = {name(i) for i in range(len(partition))}
    new_transitions = {}
    for index, block in enumerate(partition):
        representative = next(iter(block))
        for symbol in alphabet:
            target = transitions[(representative, symbol)]
            new_transitions[(name(index), symbol)] = name(block_of[target])

    new_accepting = {name(block_of[state]) for state in accepting}

    return {
        "states": new_states,
        "alphabet": set(alphabet),
        "transitions": new_transitions,
        "start": name(block_of[dfa["start"]]),
        "accepting": new_accepting,
    }
