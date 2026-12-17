# Tests

```bash
python3 tests/run.py          # all three
python3 tests/test_logic.py   # or one at a time
```

Standard library only, no display needed, nothing to install.

| Suite | Guards |
|---|---|
| `test_logic.py` | Cassette assembly: element order and coordinates, GenBank and FASTA round-trips, packaging limits, reading-frame and restriction checks, hairpin construction, sequence overrides, generated names |
| `test_human_only.py` | What the catalogue must not contain, and what every claim must carry: no route back to a removed path from any strategy, indication or saved configuration; citation wiring in both directions; each gating claim carrying and recording its source; the README's block quote matching the program verbatim |
| `test_gui.py` | The window: every control combination renders, the titre dialog fires once per entry rather than per edit, sequence overrides survive a redraw, export and save |

## `fake_tk/`

A stub `tkinter` that records calls instead of drawing. `test_gui.py` puts it first on
`sys.path`, so the whole window can be built and driven without a display or an X server —
which is also how it runs in a container. It is a test double, not a dependency: the program
itself uses the real `tkinter`.

Adding a control or a message? `test_gui.py` iterates the catalogues rather than naming
options, so new entries are covered automatically. A new empirical claim needs a `REFERENCES`
entry, or `test_human_only.py` fails on the citation-wiring check.
