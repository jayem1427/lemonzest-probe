"""Write the project libraries: lib/ProbeLib.kicad_sym (symbols) and lib/ProbeFP.pretty (footprints),
plus sym-lib-table / fp-lib-table in both board projects. usage: mklib.py"""
import os, uuid

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LIB = os.path.join(ROOT, "lib")
M3D = "${KICAD10_3DMODEL_DIR}"


def sym(name, fp, desc, ds, left, right, w=10.16):
    n = max(len(left), len(right))
    top = 2.54 * (n - 1) / 2 + 2.54
    top = round(top / 2.54) * 2.54
    o = ['  (symbol "%s" (exclude_from_sim no) (in_bom yes) (on_board yes)' % name]
    for k, v, y, hide in (("Reference", "U", top + 2.54, False), ("Value", name, top + 5.08, False), ("Footprint", fp, 0, True),
                          ("Datasheet", ds, 0, True), ("Description", desc, 0, True)):
        o.append('    (property "%s" "%s" (at 0 %s 0) (effects (font (size 1.27 1.27))%s))' % (k, v, y, " (hide yes)" if hide else ""))
    o.append('    (symbol "%s_0_1" (rectangle (start %s %s) (end %s %s) (stroke (width 0.254) (type default)) (fill (type background))))'
             % (name, -w, top, w, -top))
    o.append('    (symbol "%s_1_1"' % name)
    for side, pins in ((-1, left), (1, right)):
        for i, (pname, num, typ) in enumerate(pins):
            y = top - 2.54 - 2.54 * i
            o.append('      (pin %s line (at %s %s %d) (length 2.54) (name "%s" (effects (font (size 1.27 1.27)))) (number "%s" (effects (font (size 1.27 1.27)))))'
                     % (typ, side * (w + 2.54), y, 0 if side < 0 else 180, pname, num))
    o.append("    )\n  )")
    return "\n".join(o)


SYMS = [
    sym("MLX90394", "ProbeFP:Melexis_UTDFN-6_1.5x2mm_P0.5mm", "Melexis MLX90394 3-axis magnetometer, I2C, 1.7-3.6 V, UTDFN-6 1.5x2",
        "https://www.melexis.com/en/product/MLX90394",
        [("SDA", "1", "bidirectional"), ("SCL", "2", "input"), ("INTB", "6", "bidirectional")],
        [("VDD", "5", "passive"), ("GND", "4", "passive"), ("NC/GND", "3", "passive")]),
    sym("XB6042", "Package_DFN_QFN:UDFN-4-1EP_1x1mm_P0.65mm_EP0.48x0.48mm", "XySemi XB6042 one-cell Li-ion protection with integrated switch, DFN1x1-4",
        "https://www.lcsc.com/product-detail/C2759999.html",
        [("VDD", "1", "passive"), ("GND", "2", "passive"), ("GND", "3", "passive")],
        [("VM", "4", "passive"), ("EP", "5", "passive")]),
    sym("MCP73831_MC", "Package_DFN_QFN:DFN-8-1EP_3x2mm_P0.5mm_EP1.7x1.4mm", "Microchip MCP73831 Li-ion charger, DFN-8 2x3",
        "http://ww1.microchip.com/downloads/en/DeviceDoc/20001984g.pdf",
        [("VDD", "1", "passive"), ("VDD", "2", "passive"), ("PROG", "8", "passive"), ("VSS", "6", "passive")],
        [("VBAT", "3", "passive"), ("VBAT", "4", "passive"), ("STAT", "5", "passive"), ("EP", "9", "passive"), ("NC", "7", "no_connect")]),
    sym("MSPM0G3507_RHB", "Package_DFN_QFN:QFN-32-1EP_5x5mm_P0.5mm_EP3.45x3.45mm", "TI MSPM0G3507 Cortex-M0+ MCU, VQFN-32 (RHB) 5x5",
        "https://www.ti.com/lit/ds/symlink/mspm0g3507.pdf",
        [('PA0', '1', 'passive'), ('PA1', '2', 'passive'), ('NRST', '3', 'passive'), ('VDD', '4', 'passive'), ('VSS', '5', 'passive'), ('PA2', '6', 'passive'), ('PA3', '7', 'passive'), ('PA4', '8', 'passive'), ('PA5', '9', 'passive'), ('PA6', '10', 'passive'), ('PA7', '11', 'passive'), ('PA8', '12', 'passive'), ('PA9', '13', 'passive'), ('PA10', '14', 'passive'), ('PA11', '15', 'passive'), ('PA12', '16', 'passive')], [('VCORE', '32', 'passive'), ('PA27', '31', 'passive'), ('PA26', '30', 'passive'), ('PA25', '29', 'passive'), ('PA24', '28', 'passive'), ('PA23', '27', 'passive'), ('PA22', '26', 'passive'), ('PA21', '25', 'passive'), ('PA20/SWCLK', '24', 'passive'), ('PA19/SWDIO', '23', 'passive'), ('PA18', '22', 'passive'), ('PA17', '21', 'passive'), ('PA16', '20', 'passive'), ('PA15', '19', 'passive'), ('PA14', '18', 'passive'), ('PA13', '17', 'passive'), ('EP/VSS', '33', 'passive')], w=12.7),
    sym("BQ25155", "ProbeFP:Texas_DSBGA-20_1.6x2.0mm_Layout4x5_P0.4mm", "TI BQ25155 1-cell linear charger, power path, 1.8 V LDO, ADC, DSBGA-20",
        "https://www.ti.com/lit/ds/symlink/bq25155.pdf",
        [("IN", "A1", "passive"), ("VINLS", "E4", "passive"), ("VIO", "E1", "passive"), ("SDA", "E2", "passive"), ("SCL", "E3", "passive"),
         ("LP_N", "D3", "passive"), ("CE_N", "C2", "passive"), ("MR_N", "C1", "passive"), ("TS", "B4", "passive"), ("ADCIN", "C4", "passive")],
        [("PMID", "A2", "passive"), ("PMID", "B2", "passive"), ("BAT", "A3", "passive"), ("BAT", "B3", "passive"), ("VDD", "D1", "passive"),
         ("LSLDO", "D4", "passive"), ("INT_N", "D2", "passive"), ("PG_N", "B1", "passive"), ("NC", "C3", "passive"), ("GND", "A4", "passive")]),
    sym("TPS7A02_DQN", "Package_SON:Texas_X2SON-4_1x1mm_P0.65mm", "TI TPS7A02 25 nA-Iq 200 mA LDO, X2SON-4 1x1",
        "https://www.ti.com/lit/ds/symlink/tps7a02.pdf",
        [("IN", "4", "passive"), ("EN", "3", "passive")],
        [("OUT", "1", "passive"), ("GND", "2", "passive"), ("EP", "5", "passive")]),
    sym("TPS62840YBG", "Package_BGA:Texas_DSBGA-6_0.9x1.4mm_Layout2x3_P0.5mm", "TI TPS62840 60 nA-Iq buck converter, WCSP-6",
        "https://www.ti.com/lit/ds/symlink/tps62840.pdf",
        [("VIN", "B1", "passive"), ("EN", "C1", "passive"), ("VSET", "C2", "passive")],
        [("SW", "B2", "passive"), ("VOS", "A2", "passive"), ("GND", "A1", "passive")]),
]


def fp(name, desc, pads, body, crt, model=None, pin1=None, rr=0.2):
    """pads: (num, x, y, w, h); body/crt: half sizes (x, y)."""
    u = lambda: str(uuid.uuid4())
    o = ['(footprint "%s" (version 20260206) (generator "pcbnew") (generator_version "10.0") (layer "F.Cu")' % name,
         '\t(descr "%s")' % desc,
         '\t(property "Reference" "REF**" (at 0 %s 0) (layer "F.SilkS") (uuid "%s") (effects (font (size 0.5 0.5) (thickness 0.08))))' % (-crt[1] - 0.6, u()),
         '\t(property "Value" "%s" (at 0 %s 0) (layer "F.Fab") (uuid "%s") (effects (font (size 0.5 0.5) (thickness 0.08))))' % (name, crt[1] + 0.6, u()),
         '\t(attr smd)']
    for lay, (hx, hy), wd in (("F.Fab", body, 0.1), ("F.CrtYd", crt, 0.05)):
        o.append('\t(fp_rect (start %s %s) (end %s %s) (stroke (width %s) (type default)) (fill no) (layer "%s") (uuid "%s"))' % (-hx, -hy, hx, hy, wd, lay, u()))
    if pin1:
        o.append('\t(fp_circle (center %s %s) (end %s %s) (stroke (width 0.1) (type default)) (fill yes) (layer "F.SilkS") (uuid "%s"))'
                 % (pin1[0], pin1[1], pin1[0] + 0.05, pin1[1], u()))
    for num, x, y, w, h in pads:
        o.append('\t(pad "%s" smd roundrect (at %s %s) (size %s %s) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio %s) (uuid "%s"))' % (num, x, y, w, h, rr, u()))
    if model:
        path, sc, rot = model
        o.append('\t(model "%s" (offset (xyz 0 0 0)) (scale (xyz %s %s %s)) (rotate (xyz 0 0 %s)))' % (path, sc[0], sc[1], sc[2], rot))
    o.append(")")
    return "\n".join(o) + "\n"


FPS = {
    # Melexis UTDFN-6: body 1.5 (x) x 2.0 (y); leads 0.25 x 0.275 on the two short edges, pitch 0.5, pulled back 0.1 from the edge
    "Melexis_UTDFN-6_1.5x2mm_P0.5mm": fp(
        "Melexis_UTDFN-6_1.5x2mm_P0.5mm", "Melexis UTDFN-6 1.5x2 mm, pitch 0.5 mm (MLX90394), exposed tie bar left unsoldered",
        [("1", -0.5, 0.8, 0.25, 0.45), ("2", 0, 0.8, 0.25, 0.45), ("3", 0.5, 0.8, 0.25, 0.45),
         ("4", 0.5, -0.8, 0.25, 0.45), ("5", 0, -0.8, 0.25, 0.45), ("6", -0.5, -0.8, 0.25, 0.45)],
        (0.75, 1.0), (1.0, 1.3),
        (M3D + "/Package_DFN_QFN.3dshapes/DFN-6-1EP_2x2mm_P0.5mm_EP0.61x1.42mm.step", (1.0, 0.75, 0.6), 90), pin1=(-1.05, 1.2)),
    # TI FemtoFET F4 (YJC0003A): 1.0 x 0.6 mm; pads 1 (gate) and 2 (source) 0.25 x 0.15 at 0.35 pitch, pad 3 (drain) 0.25 x 0.5, 0.65 apart
    "Texas_FemtoFET_F4_1.0x0.6mm": fp(
        "Texas_FemtoFET_F4_1.0x0.6mm", "TI FemtoFET F4 YJC0003A, 1.0x0.6 mm (CSD17381F4): 1 gate, 2 source, 3 drain",
        [("1", -0.325, -0.175, 0.25, 0.15), ("2", -0.325, 0.175, 0.25, 0.15), ("3", 0.325, 0, 0.25, 0.5)],
        (0.5, 0.3), (0.7, 0.5),
        (M3D + "/Package_DFN_QFN.3dshapes/Texas_PicoStar_DFN-3_0.69x0.60mm.step", (1.45, 1.0, 1.0), 0), pin1=(-0.8, -0.45)),
    # TI YFP0020 DSBGA-20: 1.6 (x) x 2.0 (y), 4 columns x 5 rows at 0.4 pitch, A1 top-left, 0.22 mm NSMD lands
    "Texas_DSBGA-20_1.6x2.0mm_Layout4x5_P0.4mm": fp(
        "Texas_DSBGA-20_1.6x2.0mm_Layout4x5_P0.4mm", "TI DSBGA-20 YFP, 1.6x2.0 mm, 4x5 balls, pitch 0.4 mm (BQ25155)",
        [("%s%d" % (row, col + 1), round(-0.6 + 0.4 * col, 2), round(-0.8 + 0.4 * i, 2), 0.22, 0.22) for i, row in enumerate("ABCDE") for col in range(4)],
        (0.8, 1.0), (1.0, 1.2),
        (M3D + "/Package_BGA.3dshapes/Texas_DSBGA-6_0.757x1.01mm_Layout2x3_P0.35mm.step", (2.1, 1.98, 1.0), 0), pin1=(-1.1, -1.2), rr=0.5),
}

os.makedirs(os.path.join(LIB, "ProbeFP.pretty"), exist_ok=True)
open(os.path.join(LIB, "ProbeLib.kicad_sym"), "w", encoding="utf-8").write(
    '(kicad_symbol_lib\n  (version 20241209)\n  (generator "probe-mklib")\n  (generator_version "9.0")\n' + "\n".join(SYMS) + "\n)\n")
for n, t in FPS.items():
    open(os.path.join(LIB, "ProbeFP.pretty", n + ".kicad_mod"), "w", encoding="utf-8").write(t)
libu = LIB.replace("\\", "/")
for proj in ("probe_sensor_A", "probe_power_B"):
    d = os.path.join(ROOT, proj)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "sym-lib-table"), "w").write(
        '(sym_lib_table\n  (version 7)\n  (lib (name "ProbeLib")(type "KiCad")(uri "%s/ProbeLib.kicad_sym")(options "")(descr ""))\n)\n' % libu)
    open(os.path.join(d, "fp-lib-table"), "w").write(
        '(fp_lib_table\n  (version 7)\n  (lib (name "ProbeFP")(type "KiCad")(uri "%s/ProbeFP.pretty")(options "")(descr ""))\n)\n' % libu)
print("libraries written:", len(SYMS), "symbols,", len(FPS), "footprints")
