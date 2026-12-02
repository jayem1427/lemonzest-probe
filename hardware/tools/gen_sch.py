"""Part list + intended netlist of the two probe boards, rev 0.5 (board A is the whole probe; board B was dropped in rev 0.5 and is kept only for reference).
draw_sch.py executes the block between the ROOT and BIG assignments and draws/verifies the schematics from it."""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LIB = os.path.join(ROOT, "lib", "ProbeLib.kicad_sym").replace("\\", "/")

R = ("Device:R", "Resistor_SMD:R_0402_1005Metric")
R6 = ("Device:R", "Resistor_SMD:R_0603_1608Metric")
C = ("Device:C", "Capacitor_SMD:C_0402_1005Metric")
C6 = ("Device:C", "Capacitor_SMD:C_0603_1608Metric")
L4 = ("Device:L", "Inductor_SMD:L_0402_1005Metric")
L6 = ("Device:L", "Inductor_SMD:L_0603_1608Metric")
LED = ("Device:LED", "LED_SMD:LED_0603_1608Metric")
FET = ("Transistor_FET:CSD13380F3", "ProbeFP:Texas_FemtoFET_F4_1.0x0.6mm")   # symbol reused: 1 G, 2 S, 3 D
MH = ("Mechanical:MountingHole", "MountingHole:MountingHole_2.2mm_M2")
LEDS = ("Device:LED", "LED_SMD:LED_Kingbright_KPA-3010_3x2x1mm")   # right-angle (side-firing); pad 3 is mechanical only
LINK = ("Connector_Generic:Conn_01x04", "Connector_PinHeader_1.27mm:PinHeader_1x04_P1.27mm_Vertical")
LINKNETS = {"1": "PMID", "2": "PROBE_OD", "3": "TRIG_OUT", "4": "GND"}   # J2, the wired test output holes
WIRE2 = ("Connector_Generic:Conn_01x02", "Connector_Wire:SolderWire-0.1sqmm_1x02_P3.6mm_D0.4mm_OD1mm")


def mlx(ref, n):
    return (("ProbeLib:MLX90394", "ProbeFP:Melexis_UTDFN-6_1.5x2mm_P0.5mm"), ref, "MLX90394RLD-AAA-000",
            {"1": "SDA%d" % n, "2": "SCL%d" % n, "3": "GND", "4": "GND", "5": "MAG_PWR", "6": "MAG%d_INT" % n})


def led(dref, rref, sig, colour):
    """direct drive: PMID -> LED -> R -> MCU pin (pin low = on)."""
    k = sig + "_K"
    return [(LED, dref, colour, {"1": k, "2": "PMID"}), (R, rref, "10k", {"1": k, "2": sig})]


def ir(d1, d2, r1, r2, c=None, kind=LED, val="IR940", n=1):
    """two IR LEDs, each PMID -> 33R -> LED -> IR_K; c = local hold-up capacitor."""
    a1, a2 = "IR_A%d" % n, "IR_A%d" % (n + 1)
    return [(kind, d1, val, {"1": "IR_K", "2": a1}), (R6, r1, "33R", {"1": "PMID", "2": a1}),
            (kind, d2, val, {"1": "IR_K", "2": a2}), (R6, r2, "33R", {"1": "PMID", "2": a2})] + (
            [(C6, c, "22u", {"1": "PMID", "2": "GND"})] if c else [])


MCU = {  # MSPM0G3519 (or G3507) RHB-32 pin -> net
    "1": "SDA1", "2": "SCL1", "3": "NRST", "4": "VDD", "5": "GND", "33": "GND", "32": "VCORE",
    "18": "ACC_CS", "8": "MISO", "9": "MOSI", "10": "SCK",
    "11": "BQ_LP", "12": "TRIG_OUT", "13": "BQ_SDA", "14": "IR_TX", "15": "BQ_SCL", "16": "MAG1_INT", "17": "MAG2_INT",
    "19": "SCL2", "20": "SDA2", "21": "ACC_INT1", "22": "BTN_ZERO", "23": "SWDIO", "24": "SWCLK",
    "25": "LED_1", "26": "LED_2"}

BQ = {  # BQ25155 YFP-20 ball -> net.  C2 /CE, D2 /INT, B1 /PG, C3 NC, C4 ADCIN are left open on purpose
    "A1": "VBUS", "A2": "PMID", "B2": "PMID", "A3": "BAT", "B3": "BAT", "A4": "GND", "B4": "BQ_TS",
    "C1": "BQ_MR", "D1": "BQ_VDD", "D3": "BQ_LP", "D4": "MAG_PWR", "E1": "VDD", "E2": "BQ_SDA", "E3": "BQ_SCL", "E4": "PMID"}

A = {  # group title -> [(kind, ref, value, nets)]
 "MCU": [
    (("ProbeLib:MSPM0G3507_RHB", "Package_DFN_QFN:QFN-32-1EP_5x5mm_P0.5mm_EP3.45x3.45mm"), "U1", "MSPM0G3519SRHBR", MCU),
    (C, "C1", "10u", {"1": "VDD", "2": "GND"}), (C, "C2", "100n", {"1": "VDD", "2": "GND"}),
    (C, "C3", "470n", {"1": "VCORE", "2": "GND"}),
    (R, "R1", "10k", {"1": "VDD", "2": "NRST"}), (C, "C4", "10n", {"1": "NRST", "2": "GND"}),
    (("Switch:SW_Push", "Button_Switch_SMD:SW_SPST_B3U-1000P"), "SW1", "ZERO", {"1": "VDD", "2": "BTN_ZERO"}),
    (R, "R8", "100k", {"1": "BTN_ZERO", "2": "GND"}),
    (("Connector:Conn_ARM_SWD_TagConnect_TC2030-NL", "Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical"), "J3", "TC2030-NL",
     {"1": "VDD", "2": "SWDIO", "3": "NRST", "4": "SWCLK", "5": "GND", "6": "BQ_MR"})],
 "CHARGER + POWER PATH": [
    (("ProbeLib:BQ25155", "ProbeFP:Texas_DSBGA-20_1.6x2.0mm_Layout4x5_P0.4mm"), "U5", "BQ25155YFPR", BQ),
    (C6, "C11", "22u", {"1": "PMID", "2": "GND"}), (C, "C12", "10u", {"1": "VBUS", "2": "GND"}),
    (C, "C13", "2u2", {"1": "BAT", "2": "GND"}), (C, "C14", "2u2", {"1": "BQ_VDD", "2": "GND"}),
    (C, "C15", "2u2", {"1": "MAG_PWR", "2": "GND"}), (C, "C16", "2u2", {"1": "PMID", "2": "GND"}),
    (R, "R20", "5k1", {"1": "BQ_TS", "2": "GND"}),
    (R, "R9", "10k", {"1": "VDD", "2": "BQ_SDA"}), (R, "R10", "10k", {"1": "VDD", "2": "BQ_SCL"})],
 "MCU SUPPLY": [
    (("ProbeLib:TPS7A02_DQN", "Package_SON:Texas_X2SON-4_1x1mm_P0.65mm"), "U6", "TPS7A0218PDQNR",
     {"1": "VDD", "2": "GND", "3": "PMID", "4": "PMID", "5": "GND"}),
    (C, "C17", "2u2", {"1": "PMID", "2": "GND"}),
    (R, "R21", "0R DNP", {"1": "BQ_VDD", "2": "VDD"})],
 "MAGNETOMETERS": [
    mlx("U2", 1), mlx("U3", 2),
    (C, "C5", "100n", {"1": "MAG_PWR", "2": "GND"}), (C, "C6", "100n", {"1": "MAG_PWR", "2": "GND"}),
    (R, "R2", "4k7", {"1": "MAG_PWR", "2": "SDA1"}), (R, "R3", "4k7", {"1": "MAG_PWR", "2": "SCL1"}),
    (R, "R4", "4k7", {"1": "MAG_PWR", "2": "SDA2"}), (R, "R5", "4k7", {"1": "MAG_PWR", "2": "SCL2"}),
    (R, "R6", "100k", {"1": "MAG_PWR", "2": "MAG1_INT"}), (R, "R7", "100k", {"1": "MAG_PWR", "2": "MAG2_INT"})],
 "WAKE ACCELEROMETER": [
    (("Sensor_Motion:LIS2DE12", "Package_LGA:LGA-12_2x2mm_P0.5mm"), "U4", "LIS2DW12TR",
     {"1": "SCK", "2": "ACC_CS", "3": "MISO", "4": "MOSI", "5": "GND", "6": "GND", "7": "GND", "8": "GND",
      "9": "VDD", "10": "VDD", "12": "ACC_INT1"}),
    (C, "C7", "100n", {"1": "VDD", "2": "GND"}),
    (R, "R14", "100k DNP", {"1": "ACC_INT1", "2": "GND"})],
 "USB-C": [
    (("Connector:USB_C_Receptacle_USB2.0_16P", "Connector_USB:USB_C_Receptacle_G-Switch_GT-USB-7010ASV"), "J1", "GT-USB-7010ASV",
     {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "SH": "GND", "A4": "VBUS", "A9": "VBUS", "B4": "VBUS",
      "B9": "VBUS", "A5": "CC1", "B5": "CC2"}),
    (R, "R11", "5k1", {"1": "CC1", "2": "GND"}), (R, "R12", "5k1", {"1": "CC2", "2": "GND"})],
 "STATUS LEDS + IR TX": led("D1", "R13", "LED_1", "BLUE") + led("D2", "R15", "LED_2", "WHITE")
    + ir("D3", "D4", "R17", "R18", "C10") + ir("D5", "D6", "R24", "R25", n=3)
    + [(FET, "Q3", "CSD17381F4", {"1": "IR_TX", "2": "GND", "3": "IR_K"}), (R, "R19", "100k", {"1": "IR_TX", "2": "GND"}),
       (FET, "Q4", "CSD17381F4", {"1": "TRIG_OUT", "2": "GND", "3": "PROBE_OD"}), (R, "R26", "100k", {"1": "TRIG_OUT", "2": "GND"})],
 "BATTERY": [
    (WIRE2, "J4", "CELL", {"1": "BAT_N", "2": "BAT"}),
    (R, "R23", "0R", {"1": "BAT_N", "2": "GND"}),
    (("ProbeLib:XB6042", "Package_DFN_QFN:UDFN-4-1EP_1x1mm_P0.65mm_EP0.48x0.48mm"), "U7", "XB6042Q2SV DNP",
     {"1": "XB_VDD", "2": "BAT_N", "3": "BAT_N", "4": "GND", "5": "BAT_N"}),
    (R, "R22", "100R DNP", {"1": "BAT", "2": "XB_VDD"}), (C, "C18", "100n DNP", {"1": "XB_VDD", "2": "BAT_N"})],
 "LINK + MOUNTING": [
    (LINK, "J2", "OUT", LINKNETS),
    (MH, "H1", "M2", {}), (MH, "H2", "M2", {}), (MH, "H3", "M2", {})],
}

B = {
 "IR TX": ir("D2", "D3", "R4", "R5", "C4"),
 "WIRED TEST OUTPUT": [
    (FET, "Q3", "CSD17381F4", {"1": "TRIG_OUT", "2": "GND", "3": "PROBE_OD"}),
    (R, "R9", "100k", {"1": "TRIG_OUT", "2": "GND"}),
    (("Connector_Generic:Conn_01x02", "Connector_PinHeader_1.27mm:PinHeader_1x02_P1.27mm_Vertical"), "J3", "PROBE",
     {"1": "PROBE_OD", "2": "GND"})],
 "LINK + MOUNTING": [
    (LINK, "J1", "LINK", LINKNETS),
    (MH, "H1", "M2", {}), (MH, "H2", "M2", {}), (MH, "H3", "M2", {}), (MH, "H4", "M2", {}), (MH, "H5", "M2", {})],
}

BIG = {}
