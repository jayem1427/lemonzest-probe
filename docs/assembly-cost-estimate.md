# Assembly cost

**Rev 0.5 has not been quoted.** The upload files are in `hardware/panel/jlcpcb/`.

The only real quote on file is for rev 0.1, taken from JLCPCB's signed-in quote tool on 2026-11-29. Nothing was
ordered.

| Rev 0.1 quote, 5 probes | |
|---|---|
| Boards (4 layers, 0.8 mm, both boards in one panel) | $50.04 |
| Assembly, both sides, parts included | $249.96 |
| **Total, 3 - 4 day build** | **$300.00 ($60 per probe)** |

What will move the price for rev 0.5:

- 6 layers instead of 4, with one filled via-in-pad.
- One board per probe instead of two; two probes per 40 x 60 mm panel.
- Black solder mask and ENIG finish (for the gold wordmark).
- Different parts: a chip-scale charger with 0.4 mm ball pitch, very small leadless FETs, and parts JLCPCB has
  to order in (they can order from TI direct).

The full rev 0.1 breakdown and the earlier estimates are in the git history at tag `rev0.1`.
