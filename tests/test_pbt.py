"""Property-based tests for the Crossbones placer and verifier.

Covers three properties:
  1. build_grid always yields grids where every entry spells its answer.
  2. verify_grid accepts every grid the placer produces.
  3. Corrupting any letter in a produced grid is always rejected.

The hypothesis library is used here only (allowed in tests/ per the
project steering rules); the shipped code remains standard-library.
"""

import string
import unittest

from hypothesis import assume, given, settings
from hypothesis import strategies as st

import placer
import verifier

ALPHABET = string.ascii_uppercase

LETTERS = st.text(alphabet=ALPHABET, min_size=4, max_size=15)


@st.composite
def candidates(draw, min_size=1, max_size=6):
    """A list of candidate dicts with random uppercase alphabetic answers."""
    answers = draw(
        st.lists(
            LETTERS,
            min_size=min_size,
            max_size=max_size,
            unique=True,
        )
    )
    out = []
    for i, answer in enumerate(answers):
        out.append(
            {
                "answer": answer,
                "name": answer.lower(),
                "kind": "function",
                "file": "gen.py",
                "line": i + 1,
                "doc": "",  # empty doc: the clue-containment check is skipped
            }
        )
    return out


def symbol_map_for(cands):
    """A symbols dict keyed by answer, with empty docs (no clue)."""
    return {c["answer"]: dict(c) for c in cands}


def entry_cells(entry):
    dr, dc = (0, 1) if entry.direction == "across" else (1, 0)
    return [
        (entry.row + dr * i, entry.col + dc * i)
        for i in range(len(entry.answer))
    ]


class TestPlacerProperties(unittest.TestCase):
    @given(cands=candidates())
    @settings(max_examples=25, deadline=None)
    def test_pbt_placer_spells_answers(self, cands):
        """Property 1: every placed entry's grid cells spell its answer."""
        grid, entries = placer.build_grid(cands, attempts=5)
        self.assertGreaterEqual(len(entries), 1)
        for entry in entries:
            word = "".join(grid.get(cell, "") for cell in entry_cells(entry))
            self.assertEqual(
                word,
                entry.answer,
                f"entry {entry.answer!r} reads {word!r} from the grid",
            )

    @given(cands=candidates())
    @settings(max_examples=25, deadline=None)
    def test_pbt_verifier_accepts_placer_output(self, cands):
        """Property 2: verify_grid returns no failures for placer output."""
        grid, entries = placer.build_grid(cands, attempts=5)
        failures = verifier.verify_grid(
            grid, entries, symbol_map_for(cands), {}
        )
        self.assertEqual(
            failures,
            [],
            "verifier rejected a placer-produced grid: " + "\n".join(map(str, failures)),
        )

    @given(cands=candidates(), data=st.data())
    @settings(max_examples=25, deadline=None)
    def test_pbt_corrupted_letter_is_rejected(self, cands, data):
        """Property 3: corrupting any grid letter always triggers a failure."""
        grid, entries = placer.build_grid(cands, attempts=5)
        assume(grid)  # need at least one filled cell to corrupt

        cell = data.draw(st.sampled_from(sorted(grid)))
        original = grid[cell]
        replacement = data.draw(
            st.sampled_from([ch for ch in ALPHABET if ch != original])
        )
        corrupted = dict(grid)
        corrupted[cell] = replacement
        self.assertNotEqual(corrupted[cell], grid[cell])

        failures = verifier.verify_grid(
            corrupted, entries, symbol_map_for(cands), {}
        )
        self.assertNotEqual(
            failures,
            [],
            f"corrupting {cell} from {original!r} to {replacement!r} "
            "was not detected",
        )
        # The failure must be a grid-word or crossing check (the corruption
        # lives in the grid, not the symbol set or clues).
        kinds = {f.check for f in failures}
        self.assertTrue(
            kinds & {"grid-word", "crossing"},
            f"unexpected check kinds for a letter corruption: {kinds}",
        )


if __name__ == "__main__":
    unittest.main()
