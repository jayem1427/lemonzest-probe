"""Emit MCP call lists that build the two probe schematics (board A sensor, board B power)."""
import json, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LIB = os.path.join(ROOT, "lib", "ProbeLib.kicad_sym").replace("\\", "/")

R = ("Device:R", "Resistor_SMD:R_0402_1005Metric")
R6 = ("Device:R", "Resistor_SMD:R_0603_1608Metric")
C = ("Device:C", "Capacitor_SMD:C_0402_1005Metric")
C6 = ("Device:C", "Capacitor_SMD:C_0603_1608Metric")
LED = ("Device:LED", "LED_SMD:LED_0603_1608Metric")
FET = ("Transistor_FET:DMN2075U", "Package_TO_SOT_SMD:SOT-23")
TP = ("Connector:TestPoint", "TestPoint:TestPoint_Pad_D1.0mm")
MH = ("Mechanical:MountingHole", "MountingHole:MountingHole_2.2mm_M2")
LINK = ("Connector_Generic:Conn_01x08", "Connector_PinHeader_1.27mm:PinHeader_1x08_P1.27mm_Vertical")
LINKNETS = {"1": "VBUS", "2": "GND", "3": "VBAT", "4": "+3V3", "5": "IR_TX", "6": "TRIG_OUT", "7": "LED_B", "8": "CHG_STAT"}


def mlx(ref, n):
    return (("ProbeLib:MLX90393", "Package_DFN_QFN:QFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm"), ref, "MLX90393SLW-ABA-011",
            {"1": "MAG%d_INT" % n, "2": "MAG%d_CS" % n, "3": "SCK", "5": "MOSI", "6": "MISO", "7": "MAG_TRIG",
             "8": "+3V3", "11": "GND", "12": "GND", "13": "GND", "15": "+3V3", "17": "GND"})


A = {  # group title -> [(kind, ref, value, nets)]
 "MAGNETOMETERS (inner face, 5.6 mm apart, straddle the magnet)": [
    mlx("U1", 1), mlx("U2", 2),
    (C, "C1", "100n", {"1": "+3V3", "2": "GND"}), (C, "C2", "100n", {"1": "+3V3", "2": "GND"}),
    (C, "C3", "100n", {"1": "+3V3", "2": "GND"}), (C, "C4", "100n", {"1": "+3V3", "2": "GND"}),
    (C, "C5", "1u", {"1": "+3V3", "2": "GND"})],
 "MCU  STM32L412KBU6 (USB DFU, HSI48, no crystal)": [
    (("MCU_ST_STM32L4:STM32L412KBUx", "Package_DFN_QFN:QFN-32-1EP_5x5mm_P0.5mm_EP3.45x3.45mm"), "U3", "STM32L412KBU6",
     {"1": "+3V3", "2": "LED_R", "3": "LED_G", "4": "NRST", "5": "+3V3", "6": "MAG1_INT", "7": "VBAT_SENSE", "8": "ACC_INT1", "9": "MAG_TRIG",
      "10": "MAG1_CS", "11": "SCK", "12": "MISO", "13": "MOSI", "14": "MAG2_CS", "15": "ACC_CS", "16": "GND",
      "17": "+3V3", "18": "BTN_ZERO", "19": "VBUS_DET", "20": "CHG_STAT", "21": "USB_DM", "22": "USB_DP",
      "23": "SWDIO", "24": "SWCLK", "25": "LED_B", "26": "MAG2_INT", "29": "IR_TX",
      "30": "TRIG_OUT", "31": "BOOT0", "32": "GND", "33": "GND"}),
    (C, "C6", "100n", {"1": "+3V3", "2": "GND"}), (C, "C7", "100n", {"1": "+3V3", "2": "GND"}),
    (C, "C8", "4u7", {"1": "+3V3", "2": "GND"}), (C, "C9", "100n", {"1": "+3V3", "2": "GND"}),
    (C, "C10", "100n", {"1": "NRST", "2": "GND"}), (R, "R1", "10k", {"1": "BOOT0", "2": "GND"}),
    (("Switch:SW_Push", "Button_Switch_SMD:SW_SPST_B3U-1000P"), "SW1", "ZERO", {"1": "BTN_ZERO", "2": "GND"})],
 "WAKE ACCELEROMETER": [
    (("Sensor_Motion:LIS2DE12", "Package_LGA:LGA-12_2x2mm_P0.5mm"), "U4", "LIS2DH12TR",
     {"1": "SCK", "2": "ACC_CS", "3": "MISO", "4": "MOSI", "5": "GND", "6": "GND", "7": "GND", "8": "GND",
      "9": "+3V3", "10": "+3V3", "12": "ACC_INT1"}),
    (C, "C11", "100n", {"1": "+3V3", "2": "GND"})],
 "USB-C (charge + firmware)": [
    (("Connector:USB_C_Receptacle_USB2.0_16P", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12"), "J1", "USB-C",
     {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "SH": "GND", "A4": "VBUS", "A9": "VBUS", "B4": "VBUS",
      "B9": "VBUS", "A5": "CC1", "B5": "CC2", "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DM", "B7": "USB_DM"}),
    (R, "R2", "5k1", {"1": "CC1", "2": "GND"}), (R, "R3", "5k1", {"1": "CC2", "2": "GND"}),
    (C, "C12", "100n", {"1": "VBUS", "2": "GND"}),
    (R, "R4", "100k", {"1": "VBUS", "2": "VBUS_DET"}), (R, "R5", "100k", {"1": "VBUS_DET", "2": "GND"})],
 "BATTERY SENSE": [
    (R, "R6", "1M", {"1": "VBAT", "2": "VBAT_SENSE"}), (R, "R7", "1M", {"1": "VBAT_SENSE", "2": "GND"}),
    (C, "C13", "100n", {"1": "VBAT_SENSE", "2": "GND"})],
 "STATUS LEDS + IR TX (outer face)": [
    (LED, "D1", "RED", {"1": "LED_R", "2": "LED_R_A"}), (R, "R8", "1k", {"1": "+3V3", "2": "LED_R_A"}),
    (LED, "D2", "GREEN", {"1": "LED_G", "2": "LED_G_A"}), (R, "R9", "1k", {"1": "+3V3", "2": "LED_G_A"}),
    (LED, "D3", "IR940", {"1": "IR_K", "2": "IR_A1"}), (R6, "R10", "33R", {"1": "VBAT", "2": "IR_A1"}),
    (LED, "D4", "IR940", {"1": "IR_K", "2": "IR_A2"}), (R6, "R11", "33R", {"1": "VBAT", "2": "IR_A2"}),
    (FET, "Q1", "DMN2075U", {"1": "IR_TX", "2": "GND", "3": "IR_K"}),
    (R, "R12", "100k", {"1": "IR_TX", "2": "GND"}), (C6, "C14", "22u", {"1": "VBAT", "2": "GND"})],
 "BOARD LINK + DEBUG PADS + MOUNTING": [
    (LINK, "J2", "LINK", LINKNETS),
    (TP, "TP1", "SWDIO", {"1": "SWDIO"}), (TP, "TP2", "SWCLK", {"1": "SWCLK"}), (TP, "TP3", "NRST", {"1": "NRST"}),
    (TP, "TP4", "BOOT0", {"1": "BOOT0"}), (TP, "TP5", "3V3", {"1": "+3V3"}), (TP, "TP6", "GND", {"1": "GND"}),
    (MH, "H1", "M2", {}), (MH, "H2", "M2", {}), (MH, "H3", "M2", {})],
}

B = {
 "CHARGER  MCP73831 (47k -> 21 mA, 0.6C for LIR1040 35 mAh)": [
    (("Battery_Management:MCP73831-2-OT", "Package_TO_SOT_SMD:SOT-23-5"), "U1", "MCP73831T-2ACI/OT",
     {"1": "CHG_N", "2": "GND", "3": "VBAT", "4": "VBUS", "5": "PROG"}),
    (R, "R1", "47k", {"1": "PROG", "2": "GND"}),
    (C, "C1", "4u7", {"1": "VBUS", "2": "GND"}), (C, "C2", "4u7", {"1": "VBAT", "2": "GND"}),
    (LED, "D1", "ORANGE", {"1": "CHG_N", "2": "CHG_A"}), (R, "R2", "1k", {"1": "VBUS", "2": "CHG_A"}),
    (R, "R3", "100k", {"1": "CHG_N", "2": "CHG_STAT"})],
 "CELL PROTECTION  DW01A + 2x NFET (low side)": [
    (("Battery_Management:DW01A", "Package_TO_SOT_SMD:SOT-23-6"), "U2", "DW01A",
     {"1": "DW_OD", "2": "DW_CS", "3": "DW_OC", "5": "DW_VCC", "6": "BAT_N"}),
    (R, "R4", "100R", {"1": "VBAT", "2": "DW_VCC"}), (C, "C3", "100n", {"1": "DW_VCC", "2": "BAT_N"}),
    (R, "R5", "1k", {"1": "DW_CS", "2": "GND"}),
    (FET, "Q1", "DMN2075U", {"1": "DW_OD", "2": "BAT_N", "3": "FET_MID"}),
    (FET, "Q2", "DMN2075U", {"1": "DW_OC", "2": "GND", "3": "FET_MID"}),
    (("Connector_Generic:Conn_01x02", "Connector_Wire:SolderWire-0.1sqmm_1x02_P3.6mm_D0.4mm_OD1mm"), "J2", "LIR1040",
     {"1": "VBAT", "2": "BAT_N"})],
 "3V3 LDO  XC6206 (1 uA Iq)": [
    (("Regulator_Linear:XC6206PxxxMR", "Package_TO_SOT_SMD:SOT-23"), "U3", "XC6206P332MR",
     {"1": "GND", "2": "+3V3", "3": "VBAT"}),
    (C, "C4", "1u", {"1": "VBAT", "2": "GND"}), (C, "C5", "1u", {"1": "+3V3", "2": "GND"})],
 "IR TX + STATUS LED (outer face)": [
    (LED, "D2", "IR940", {"1": "IR_K", "2": "IR_A1"}), (R6, "R6", "33R", {"1": "VBAT", "2": "IR_A1"}),
    (LED, "D3", "IR940", {"1": "IR_K", "2": "IR_A2"}), (R6, "R7", "33R", {"1": "VBAT", "2": "IR_A2"}),
    (FET, "Q3", "DMN2075U", {"1": "IR_TX", "2": "GND", "3": "IR_K"}),
    (R, "R8", "100k", {"1": "IR_TX", "2": "GND"}), (C6, "C6", "22u", {"1": "VBAT", "2": "GND"}),
    (LED, "D4", "GREEN", {"1": "LED_B", "2": "LED_B_A"}), (R, "R9", "1k", {"1": "+3V3", "2": "LED_B_A"})],
 "WIRED TEST OUTPUT  NPN open collector": [
    (("Transistor_BJT:MMBT3904", "Package_TO_SOT_SMD:SOT-23"), "Q4", "MMBT3904",
     {"1": "TRIG_B", "2": "GND", "3": "PROBE_OC"}),
    (R, "R10", "1k", {"1": "TRIG_OUT", "2": "TRIG_B"}), (R, "R11", "100k", {"1": "TRIG_OUT", "2": "GND"}),
    (("Connector_Generic:Conn_01x03", "Connector_PinHeader_1.27mm:PinHeader_1x03_P1.27mm_Vertical"), "J3", "PROBE",
     {"1": "PROBE_OC", "2": "GND", "3": "VBUS"})],
 "BOARD LINK + MOUNTING": [
    (LINK, "J1", "LINK", LINKNETS),
    (MH, "H1", "M2", {}), (MH, "H2", "M2", {}), (MH, "H3", "M2", {}), (MH, "H4", "M2", {}), (MH, "H5", "M2", {})],
}

BIG = {"U3A": (60, 70), "J1A": (50, 60), "U1A": (50, 40), "U2A": (50, 40), "U4A": (50, 40)}


def build(name, groups, title):
    proj = os.path.join(ROOT, name).replace("\\", "/")
    sch = "%s/%s.kicad_sch" % (proj, name)
    calls = [{"name": "create_project", "arguments": {"path": proj, "name": name}}]
    if name.endswith("A"):
        pins = []
        left = [("INT", 1, "output"), ("~{CS}", 2, "input"), ("SCLK", 3, "input"), ("MOSI", 5, "input"),
                ("MISO", 6, "output"), ("INT/TRIG", 7, "bidirectional"), ("A1", 11, "input"), ("A0", 12, "input")]
        right = [("VDD", 15, "power_in"), ("VDDIO", 8, "power_in"), ("VSS", 13, "power_in"), ("EP", 17, "passive"),
                 ("NC", 4, "no_connect"), ("NC", 9, "no_connect"), ("NC", 10, "no_connect"), ("NC", 14, "no_connect"),
                 ("NC", 16, "no_connect")]
        for i, (n, num, t) in enumerate(left):
            pins.append({"name": n, "number": str(num), "type": t, "at": {"x": -12.7, "y": 10.16 - 2.54 * i, "angle": 180}, "length": 2.54})
        for i, (n, num, t) in enumerate(right):
            pins.append({"name": n, "number": str(num), "type": t, "at": {"x": 12.7, "y": 10.16 - 2.54 * i, "angle": 0}, "length": 2.54})
        calls.append({"name": "create_symbol", "arguments": {
            "libraryPath": LIB, "name": "MLX90393", "referencePrefix": "U",
            "description": "Melexis MLX90393 3-axis magnetometer, SPI/I2C, QFN-16 3x3",
            "keywords": "magnetometer hall 3D triaxis", "datasheet": "https://www.melexis.com/en/documents/documentation/datasheets/datasheet-mlx90393",
            "footprint": "Package_DFN_QFN:QFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm", "pins": pins}})
        calls.append({"name": "register_symbol_library", "arguments": {"libraryPath": LIB, "libraryName": "ProbeLib", "scope": "project", "projectPath": proj}})
    y = 30
    texts = [{"name": "add_schematic_text", "arguments": {"schematicPath": sch, "text": title, "position": [20, 14], "fontSize": 3, "bold": True}}]
    for gtitle, comps in groups.items():
        texts.append({"name": "add_schematic_text", "arguments": {"schematicPath": sch, "text": gtitle, "position": [20, y - 8], "fontSize": 2, "bold": True}})
        x, rowh, items = 35, 28, []
        for (sym, fp), ref, val, nets in comps:
            w, h = (64, 76) if len(nets) > 20 else (52, 50) if len(nets) > 8 else (44, 34) if len(nets) > 3 else (26, 28)
            if x + w > 400:
                x, y = 35, y + rowh
                rowh = 28
            rowh = max(rowh, h)
            items.append({"symbol": sym, "reference": ref, "value": val, "footprint": fp,
                          "position": {"x": round((x + w / 2) / 1.27) * 1.27, "y": round((y + h / 2) / 1.27) * 1.27}, "nets": nets})
            x += w
        calls.append({"name": "batch_add_and_connect", "arguments": {"schematicPath": sch, "components": items, "labelType": "label"}})
        y += rowh + 14
    calls += texts
    json.dump(calls, open(os.path.join(ROOT, "tools", "build_%s.json" % name), "w"), indent=1)
    print(name, "calls", len(calls), "page height needed", y)


build("probe_sensor_A", A, "LemonZest touch probe - SENSOR BOARD A (front, 0.6 mm, sensors on inner face)")
build("probe_power_B", B, "LemonZest touch probe - POWER BOARD B (back, 0.6 mm, battery clip side)")
