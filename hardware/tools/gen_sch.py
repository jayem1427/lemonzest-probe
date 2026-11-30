"""Part list + intended netlist of the two probe boards, rev 0.2 (board A sensor, board B power).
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
LINK = ("Connector_Generic:Conn_01x08", "Connector_PinHeader_1.27mm:PinHeader_1x08_P1.27mm_Vertical")
LINKNETS = {"1": "VBUS", "2": "GND", "3": "VBAT", "4": "VDD", "5": "IR_TX", "6": "TRIG_OUT", "7": "LED_B", "8": "GND"}


def mlx(ref, n):
    return (("ProbeLib:MLX90394", "ProbeFP:Melexis_UTDFN-6_1.5x2mm_P0.5mm"), ref, "MLX90394RLD-AAA-000",
            {"1": "SDA%d" % n, "2": "SCL%d" % n, "3": "GND", "4": "GND", "5": "MAG_PWR", "6": "MAG%d_INT" % n})


def led(dref, rref, qref, pref, sig, colour):
    k, a = sig + "_K", sig + "_A"
    return [(R, rref, "10k", {"1": "VBAT", "2": a}), (LED, dref, colour, {"1": k, "2": a}),
            (FET, qref, "CSD17381F4", {"1": sig, "2": "GND", "3": k}), (R, pref, "1M", {"1": sig, "2": "GND"})]


def ir(d1, d2, r1, r2, q, rp, c):
    return [(LED, d1, "IR940", {"1": "IR_K", "2": "IR_A1"}), (R6, r1, "33R", {"1": "VBAT", "2": "IR_A1"}),
            (LED, d2, "IR940", {"1": "IR_K", "2": "IR_A2"}), (R6, r2, "33R", {"1": "VBAT", "2": "IR_A2"}),
            (FET, q, "CSD17381F4", {"1": "IR_TX", "2": "GND", "3": "IR_K"}),
            (R, rp, "100k", {"1": "IR_TX", "2": "GND"}), (C6, c, "22u", {"1": "VBAT", "2": "GND"})]


MCU = {  # MSPM0G3519 (or G3507) RHB-32 pin -> net
    "1": "SDA1", "2": "SCL1", "3": "NRST", "4": "VDD", "5": "GND", "33": "GND", "32": "VCORE",
    "18": "ACC_CS", "8": "MISO", "9": "MOSI", "10": "SCK",
    "12": "TRIG_OUT", "13": "LED_B", "14": "IR_TX", "15": "MAG_PWR", "16": "MAG1_INT", "17": "MAG2_INT",
    "19": "SCL2", "20": "SDA2", "21": "ACC_INT1", "22": "BTN_ZERO", "23": "SWDIO", "24": "SWCLK",
    "25": "LED_R", "26": "LED_G", "29": "VBAT_SENSE"}

A = {  # group title -> [(kind, ref, value, nets)]
 "MCU": [
    (("ProbeLib:MSPM0G3507_RHB", "Package_DFN_QFN:QFN-32-1EP_5x5mm_P0.5mm_EP3.45x3.45mm"), "U1", "MSPM0G3519SRHBR", MCU),
    (C, "C1", "10u", {"1": "VDD", "2": "GND"}), (C, "C2", "100n", {"1": "VDD", "2": "GND"}),
    (C, "C3", "470n", {"1": "VCORE", "2": "GND"}),
    (R, "R1", "47k", {"1": "VDD", "2": "NRST"}), (C, "C4", "10n", {"1": "NRST", "2": "GND"}),
    (("Switch:SW_Push", "Button_Switch_SMD:SW_SPST_B3U-1000P"), "SW1", "ZERO", {"1": "VDD", "2": "BTN_ZERO"}),
    (R, "R8", "100k", {"1": "BTN_ZERO", "2": "GND"}),
    (R, "R9", "10M", {"1": "VBAT", "2": "VBAT_SENSE"}), (R, "R10", "4M7", {"1": "VBAT_SENSE", "2": "GND"}),
    (C, "C8", "100n", {"1": "VBAT_SENSE", "2": "GND"}),
    (("Connector:Conn_ARM_SWD_TagConnect_TC2030-NL", "Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical"), "J3", "TC2030-NL",
     {"1": "VDD", "2": "SWDIO", "3": "NRST", "4": "SWCLK", "5": "GND"})],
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
    (C, "C7", "100n", {"1": "VDD", "2": "GND"})],
 "USB-C": [
    (("Connector:USB_C_Receptacle_USB2.0_16P", "Connector_USB:USB_C_Receptacle_G-Switch_GT-USB-7010ASV"), "J1", "GT-USB-7010ASV",
     {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "SH": "GND", "A4": "VBUS", "A9": "VBUS", "B4": "VBUS",
      "B9": "VBUS", "A5": "CC1", "B5": "CC2"}),
    (R, "R11", "5k1", {"1": "CC1", "2": "GND"}), (R, "R12", "5k1", {"1": "CC2", "2": "GND"})],
 "STATUS LEDS + IR TX": led("D1", "R13", "Q1", "R14", "LED_R", "RED") + led("D2", "R15", "Q2", "R16", "LED_G", "GREEN")
    + ir("D3", "D4", "R17", "R18", "Q3", "R19", "C10"),
 "LINK + MOUNTING": [
    (LINK, "J2", "LINK", LINKNETS),
    (MH, "H1", "M2", {}), (MH, "H2", "M2", {}), (MH, "H3", "M2", {})],
}

B = {
 "CHARGER": [
    (("ProbeLib:MCP73831_MC", "Package_DFN_QFN:DFN-8-1EP_3x2mm_P0.5mm_EP1.7x1.4mm"), "U1", "MCP73831T-2ACI/MC",
     {"1": "VBUS", "2": "VBUS", "3": "VBAT", "4": "VBAT", "5": "CHG_N", "6": "GND", "8": "PROG", "9": "GND"}),
    (R, "R1", "47k", {"1": "PROG", "2": "GND"}),
    (C, "C1", "4u7", {"1": "VBUS", "2": "GND"}), (C, "C2", "4u7", {"1": "VBAT", "2": "GND"}),
    (LED, "D1", "RED", {"1": "CHG_N", "2": "CHG_A"}), (R, "R2", "10k", {"1": "VBUS", "2": "CHG_A"})],
 "CELL PROTECTION": [
    (("ProbeLib:XB6042", "Package_DFN_QFN:UDFN-4-1EP_1x1mm_P0.65mm_EP0.48x0.48mm"), "U2", "XB6042Q2SV",
     {"1": "XB_VDD", "2": "BAT_N", "3": "BAT_N", "4": "GND", "5": "BAT_N"}),
    (R, "R3", "100R", {"1": "VBAT", "2": "XB_VDD"}), (C, "C3", "100n", {"1": "XB_VDD", "2": "BAT_N"}),
    (("Connector_Generic:Conn_01x02", "Connector_Wire:SolderWire-0.1sqmm_1x02_P3.6mm_D0.4mm_OD1mm"), "J2", "LIR1040",
     {"1": "BAT_N", "2": "VBAT"})],
 "1V8 BUCK": [
    (("ProbeLib:TPS62840YBG", "Package_BGA:Texas_DSBGA-6_0.9x1.4mm_Layout2x3_P0.5mm"), "U3", "TPS62840YBGR",
     {"B1": "VBAT", "C1": "VBAT", "C2": "GND", "B2": "BUCK_SW", "A2": "VDD", "A1": "GND"}),
    (L6, "L1", "2u2", {"1": "BUCK_SW", "2": "VDD"}),
    (C, "C5", "4u7", {"1": "VBAT", "2": "GND"}), (C, "C6", "10u", {"1": "VDD", "2": "GND"})],
 "IR TX + STATUS LED": ir("D2", "D3", "R4", "R5", "Q1", "R6", "C4") + led("D4", "R7", "Q2", "R8", "LED_B", "GREEN"),
 "WIRED TEST OUTPUT": [
    (FET, "Q3", "CSD17381F4", {"1": "TRIG_OUT", "2": "GND", "3": "PROBE_OD"}),
    (R, "R9", "100k", {"1": "TRIG_OUT", "2": "GND"}),
    (("Connector_Generic:Conn_01x03", "Connector_PinHeader_1.27mm:PinHeader_1x03_P1.27mm_Vertical"), "J3", "PROBE",
     {"1": "PROBE_OD", "2": "GND", "3": "VBUS"})],
 "LINK + MOUNTING": [
    (LINK, "J1", "LINK", LINKNETS),
    (MH, "H1", "M2", {}), (MH, "H2", "M2", {}), (MH, "H3", "M2", {}), (MH, "H4", "M2", {}), (MH, "H5", "M2", {})],
}

BIG = {}
