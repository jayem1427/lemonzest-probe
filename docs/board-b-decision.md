# Board B: keep it or drop it?

**Current position (2026-12-01): keep board B, as an option.** It stays in the design files and in the panel.
Board A is a complete probe without it, and the logic checks test that. Nothing below is decided for good; this
page records both sides so the choice can be made once there is evidence.

## What board B is in rev 0.4

- Two IR LEDs that face backwards, away from board A.
- The wired test output: one transistor and a 3-pin header (open-collector output, ground, 5 V in).
- One 22 uF capacitor for the LED pulses.
- Four soldered wires to board A. No chip, no firmware of its own.

## The fact that forces the question

Placed in `probe mule v201`, board B occupies the same space as the printed battery shell: about 200 mm3 of
overlap across the whole board. With the shell hidden, board B touches nothing else. So as the model stands it
is the shell **or** board B, and the probe body is treated as final.

| With the battery shell (board B left off) | Board B fitted (shell hidden) |
|---|---|
| ![Back, shell](images/fusion_assembly_back_rev041.png) | ![Back, board B](images/fusion_board_B_option_rev041.png) |

## For keeping it

1. **Rear IR coverage.** Board A has two LEDs facing forward and two firing out of its side edges. That leaves a
   blind wedge directly behind the probe. Which way the probe faces in the spindle is not controlled, and no
   receiver position has been chosen, so the wedge may matter. Only board B fills it.
2. **A wired output for the first tests.** No IR receiver exists yet. The wired output lets the trigger be
   timed on a bench or wired to a controller input before any receiver is built. Shopkeeper asked for it
   ("for now, just do npn output").
3. **It is already done and costs little.** It is routed, checked and in the panel. Its parts are two LEDs, a
   transistor, a capacitor and four resistors. Leaving it unfitted costs nothing but its share of the panel.
4. **Keeping it does not constrain board A.** The only trace of it on board A is four link holes.
5. **It keeps the question open.** Dropping it now means doing the layout again if the first tests show the
   rear wedge is a problem.

## For dropping it

1. **It does not fit the final body.** Fitting it means changing the shell, or finding the cell another home.
   Shopkeeper hid board B in the v201 model and drew the shell in its place. That may mean the design has moved
   on; that reading is mine and has not been confirmed.
2. **The wired output does not need its own board.** The trigger signal is already on one of board A's link
   holes. A wire from there gives a 1.8 V logic output; the transistor could move to board A in a later
   revision.
3. **Less IR current.** With all six LEDs the pulse is about 480 mA and the checks warn that the supply could
   sag by 0.7 V during a burst. Four LEDs draw about a third less.
4. **Simpler build.** No four wires hand-soldered past the mechanism, fewer parts, a smaller panel.
5. **Rear coverage is unproven as a need.** If the receiver sits where a front or side LED always reaches it,
   the rear pair adds nothing.

## What would settle it

- **Shopkeeper's answer** on whether a rear board is still part of the mechanical design (question 1 in the
  [pre-order checklist](pre-order-checklist.md)).
- **A bench test of IR coverage** with board A alone: turn the probe through a full circle in front of a
  receiver and note where the signal is lost.
- **Where the receiver goes** in the machine.

Until then: board B stays in the files, hidden in the Fusion model, and is not fitted to a probe that uses the
printed battery shell.
