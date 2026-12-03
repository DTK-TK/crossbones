# Crossbones

Turns a Python codebase into a crossword that teaches you the code.
Every answer is a real symbol from the repo, and a verifier guarantees the puzzle can't invent things.

**Live app:** https://crossbones-lp3rm8802-vishakha19.vercel.app/
**Demo puzzle:** https://crossbones-lp3rm8802-vishakha19.vercel.app/crossword.html

## The stitch (Frankenstein)
Three things that don't belong together, joined by a fourth:
1. **Static analysis:** `extractor.py` pulls function, class and file names from a repo using Python's `ast`.
2. **A crossword layout algorithm:** `placer.py` is a greedy placer, best of 50 shuffled attempts.
3. **An LLM clue writer:** `clues.py` writes one-line clues (gpt-oss-20b on Groq), cached in `clues_cache.json`.
4. **The verifier:** `verifier.py` checks that every answer is a real symbol, every grid word matches its answer, no clue contains its own answer, and every crossing agrees.

## Two ways to use it
- **Demo page** (`/crossword.html`): a puzzle built from the `click` library, with LLM-written clues and a live verification report. Try the "fake answer" button to watch the checks reject an invented word.
- **Web app** (`/`): paste any public GitHub Python repo, or click an example, and get a fresh puzzle built by the same extractor, placer and verifier. Live puzzles use template clues from docstrings; the demo page shows the LLM-written clues.

## Run it locally
Requires Python 3 (standard library only).

```
python crossbones.py <path-to-a-python-repo>
```

This prints the verified grid and clues and writes `crossword.html`.

Optional LLM clues: set `GROQ_API_KEY` in your terminal first. Clues are cached, so reruns are free.

## See the verifier reject a fake answer
```
python demo_verifier.py <path-to-a-python-repo>
```

## Tests
Property-based tests use `hypothesis` (tests only). Everything else is standard library.

```
python -m pip install hypothesis
python -m unittest discover tests
```

## How Kiro was used
- **Spec-driven development** (`.kiro/specs/`): requirements, design and tasks. Kiro built the placer, the verifier and their tests from the task list, run in batches in Supervised mode.
- **Steering** (`.kiro/steering/`): project rules that kept Kiro on a standard-library, unittest-only, "answers must be real symbols" track.
- **Agent hook** (`.kiro/hooks/`): a save-triggered hook that runs the unittest suite when `placer.py` or `verifier.py` changes, created through Kiro's Hook UI.
- **Property-based testing:** `hypothesis` checks that every placer grid spells its answers, that the verifier accepts every placer grid, and that corrupting any letter is always rejected. 30 tests pass.
- **MCP** (`mcp_server.py`, `.kiro/settings/mcp.json`): a standard-library MCP server exposes `is_real_symbol` so Kiro can confirm a symbol is real and reject a made-up one while it works.

## License
MIT