# Assembly cost estimate (not a quote)

Prepared 2026-11-29 from published fee tables and distributor prices. A real quote needs the Gerber, BOM and
placement files uploaded to the fab's site under an account; that has not been done. Treat every number as
an estimate to be replaced by the fab's own figure.

## Update: one panel instead of two orders

Both boards are now combined in one fabrication panel (`hardware/panel/`): 66.1 x 37.1 mm, 4-layer, 0.8 mm,
board A and board B side by side in a frame with break-off tabs, tooling holes and fiducials. Board B is
unchanged electrically; it simply gains two unused inner layers and 0.2 mm of thickness. Upload files are in
`hardware/panel/jlcpcb/` (Gerber zip, BOM, placement).

![Panel](images/panel_top.png)

Bare-panel price read from JLCPCB's live calculator on 2026-11-29 (5 panels, 4-layer, 0.8 mm, "2 designs",
"Panel by Customer", default finish):

| Line | Price |
|---|---|
| Engineering fee | $25.00 |
| Panel | $16.54 |
| Surface finish | $5.10 |
| Board | $1.60 |
| **Bare panels, 5 pcs** | **$48.24** |
| Shipping estimate (UPS Express Saver, duties paid) | $25.51 |

The calculator greys out 0.4 and 0.6 mm for 4 layers, confirming 0.8 mm is JLCPCB's thinnest 4-layer board.
It will not price assembly until the Gerber zip is uploaded, so the assembly lines below are still from the fee table:

| Item | 5 panels (= 5 probes) | Basis |
|---|---|---|
| Bare panels | $48.24 | live calculator |
| Assembly setup + stencils + handling + stencil storage, double-sided, one design | $87.40 | JLCPCB help page |
| Part loading fees, 26 part types | $39 - $80 | $1.50 - $3.07 each |
| Solder joints (251 per panel) | about $2 | $0.0016 per joint |
| Components x 5 | about $85 | see below |
| Shipping | $25.51 | live calculator |
| **Estimated total** | **about $290 - $330, i.e. roughly $60 - $65 per probe** | |

That is about $60 - $120 less than ordering the two boards separately (estimate below). The saving is smaller than
first guessed because JLCPCB charges $41.54 in engineering and panel fees for a two-design panel.

To turn this into a real quote: on the JLCPCB quote page choose 4 layers, 0.8 mm, Different Design = 2,
Panel by Customer, upload `probe_panel_gerbers.zip`, switch on PCB Assembly (both sides, 5 pcs), then upload
`probe_panel_bom.csv` and `probe_panel_cpl.csv` and confirm the part matches.

## Original estimate: two separate orders

## What drives the cost

- **Two separate designs**, so every fixed fee is paid twice.
- **Parts on both faces of both boards.** At JLCPCB that forces "Standard" assembly, whose setup and stencil fees are about six times the "Economic" ones.
- **Small quantity.** Fixed fees dominate; parts and bare boards are a minor share.

## JLCPCB, 5 sets (5 x board A + 5 x board B), Standard PCBA, both faces

| Item | Board A | Board B | Basis |
|---|---|---|---|
| Setup fee, double-sided | $51.12 | $51.12 | JLCPCB help page |
| Stencils, double-sided | $16.42 | $16.42 | JLCPCB help page |
| Handling fee (minimum) | $14.93 | $14.93 | JLCPCB help page |
| Stencil storage | $4.93 | $4.93 | JLCPCB help page |
| Part loading fees | $29 - $58 (19 part types) | $26 - $52 (17 part types) | $1.50 - $3.07 per unique part; Standard charges every part type |
| Solder joints | about $2 | about $1 | $0.0016 per joint |
| Components x 5 | about $70 | about $15 | see below |
| Bare boards x 5 | $10 - $30 (4-layer, 0.8 mm) | $5 - $15 (2-layer, 0.6 mm) | typical small-board pricing; thin boards may add a surcharge |
| **Subtotal** | **$198 - $247** | **$134 - $170** | |

| | |
|---|---|
| Both boards | $332 - $417 |
| Shipping (DHL/FedEx class) | $20 - $35 |
| **Estimated total, 5 sets** | **about $350 - $450, i.e. $70 - $90 per probe** |
| Import duty / tax | not included; depends on your country |

For 2 assembled sets (JLCPCB's practical minimum) the fixed fees are unchanged, so expect roughly $300 - $380.

### Component cost per board A (the expensive one)

| Part | Each | Per board | Source |
|---|---|---|---|
| STM32L412KBU6 (LCSC C529439) | $5.22 at qty 1 | $5.22 | LCSC listing |
| MLX90393SLW-ABA-011-RE (LCSC C2649492) | $2.47 at qty 1 | $4.94 | LCSC listing |
| LIS2DH12TR | about $1 | $1 | not checked - typical |
| USB-C receptacle, LEDs, button, FET, passives | - | about $2 | not checked - typical |
| **Total** | | **about $13** | |

Board B's parts (charger, protection, regulator, transistors, LEDs, passives) come to about $2 - $3 per board.
The charger is the part Dan Mills linked in the channel (MCP73831T-2ACI/OT, LCSC C424093).

## PCBWay

No reliable public fee table was found; third-party guides quote turnkey setup of roughly $88 - $150 per design and a
10 - 30 % markup on parts, and PCBWay advertises a "$29 for 20 pcs" assembly promotion that excludes boards and parts.
On that basis the same 5 sets would land somewhere around **$350 - $600**, most likely above JLCPCB.

Reasons to pay it anyway:
- PCBWay will build a 0.6 mm 4-layer board, which keeps board A at the thickness in `probe v218`.
- They source any part, so nothing depends on JLCPCB's parts library.
- More tolerant of very small boards and unusual requests; a person reviews the order.

## Ways to cut the cost

| Change | Saving | Trade-off |
|---|---|---|
| Put both boards in one panel as one design (make board B 4-layer, 0.8 mm too) | about $90 - $130: one set of fixed fees, shared loading fees for common parts | Board B gets 0.2 mm thicker; needs a panel drawing |
| Have only board A assembled; hand-solder board B (largest parts are SOT-23, smallest 0402) | about $135 - $170 | An evening with a soldering iron |
| Move board B's inner-face passives to the outer face | about $60: board B drops to single-sided, and may qualify for Economic assembly | Re-layout of board B |
| Order 10 sets instead of 5 | Per-probe cost falls to roughly $45 - $55 | Committing to an untested design |

## Before asking for a real quote

1. Work through [pre-order-checklist.md](pre-order-checklist.md) first; several items change the BOM.
2. Confirm on the fab's site: minimum board size for assembly (these are 23.5 mm wide and will need rails or a panel), whether 0.6 mm and 0.8 mm boards are accepted for assembly, and that the MLX90393 and STM32L412 are in stock in their library.
3. Files to upload are in `hardware/docs/<board>/fab/` (Gerbers, drill, placement) and `hardware/docs/<board>/<board>_bom.csv`. JLCPCB's BOM tool needs an LCSC part number per line; only the three numbers above have been looked up.
4. Leave unpopulated: the 1x8 link holes, the 1x3 output holes, the battery pads, test pads and mounting holes.

## Sources

- [JLCPCB: PCB assembly price](https://jlcpcb.com/help/article/pcb-assembly-price)
- [Extended part fees example](https://nexteverything.io/guides/jlcpcb-extended-part-fees/)
- [JLCPCB vs PCBWay comparison (2026)](https://lead-pcb.com/blog/jlcpcb-vs-pcbway/)
- [PCBWay assembly page](https://www.pcbway.com/pcb-assembly.html)
- [Best PCB assembly services for small batches (2026)](https://pamfinds.com/guides/best-pcb-assembly-services/)
- [LCSC: MLX90393SLW-ABA-011-RE](https://www.lcsc.com/product-detail/3D-Magnetic-Sensors_Melexis-MLX90393SLW-ABA-011-RE_C2649492.html)
- [LCSC: STM32L412KBU6](https://www.lcsc.com/product-detail/Microcontroller-Units-MCUs-MPUs-SOCs_STMicroelectronics-STM32L412KBU6_C529439.html)
