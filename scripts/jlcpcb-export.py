#!/usr/bin/env python3
"""Produce the JLCPCB order files for one board, with kicad-cli in a container.

    scripts/jlcpcb-export.py epanel-io/v1.1/bottom/bottom.kicad_pcb

Writes the three files an order needs, and nothing else:

    <board dir>/order/<name>-GERBER.zip     the ten gerbers, two drill files, two drill maps
    <board dir>/order/<name>-CPL.csv        where each part sits and which way round
    <board dir>/order/<name>-BOM.csv        what to buy

The loose gerbers are staged, zipped and deleted. Every one of them can be read
back out of the archive unchanged, so keeping a second copy beside it only
creates two things that can disagree. A subdirectory here would mean an output
the three files cannot produce; there is none.

The plugin itself cannot run here: it is a wxPython dialog with no CLI, and its
BOM and CPL read per-part choices (populate, in BOM, in CPL, LCSC number,
rotation correction) out of its own jlcpcb/project.db, which no KiCad file
holds. The gerbers and drill files are plain kicad-cli output and come out
identical: checked against the committed gate-driver/v1/jlcpcb, same file names
and the same coordinates in all twelve files.

The difference that remains is the two CSVs. The plugin lists only the parts
marked for assembly; this lists every part of the board, LCSC column filled from
the schematic where the symbol carries one. Drop the lines you do not order, by
hand or on the JLCPCB site.

`kicad-cli pcb export pos` cannot write a JLCPCB placement file. It reports the
footprint anchor, which sits on pin 1 of a connector, and it reports the KiCad
orientation for footprints on the back, which is mirrored from what a machine
loading the board from below needs. The CPL here is computed with pcbnew instead,
the way the plugin does it: the position is the centre of the bounding box of the
soldered pads, and a back-side angle becomes (180 - angle) % 360.

Rotation corrections are reported, never applied. JLCPCB orients some packages
differently from KiCad, and the plugin keeps a table of per-footprint fixes. No
board in this repository has ever needed one, applying a wrong one silently turns
a part around, and nothing here can be tested before it is soldered, so a match
is printed for you to decide on.

The repository is mounted read-only, only the output directory is writable.
"""

import csv
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

IMAGE = "kicad/kicad:10.0"

LAYERS = (
    "F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,F.Paste,B.Paste,Edge.Cuts,Cmts.User"
)

# kicad-cli layer name -> the name the plugin gave the file
GERBER_NAMES = {
    "F_Cu": "CuTop",
    "B_Cu": "CuBottom",
    "F_Mask": "MaskTop",
    "B_Mask": "MaskBottom",
    "F_Silkscreen": "SilkTop",
    "B_Silkscreen": "SilkBottom",
    "F_Paste": "PasteTop",
    "B_Paste": "PasteBottom",
    "Edge_Cuts": "EdgeCuts",
    "User_Comments": "VScore",
}

# "Library_Name:Footprint_Name" -> "Footprint_Name", the form the order files use
FOOTPRINT_LIBRARY = re.compile(r"^[A-Za-z0-9_.-]+:")

# Rotations JLCPCB applies to a package that KiCad draws at another angle, from
# JLCKicadTools, which is where the plugin downloads its own defaults:
# https://raw.githubusercontent.com/matthewlai/JLCKicadTools/master/jlc_kicad_tools/cpl_rotations_db.csv
# Only reported, never applied. Refresh it when a board carries a package that
# none of these patterns name.
ROTATION_CORRECTIONS = (
    (r"^R_Array_Convex_", 90), (r"^R_Array_Concave_", 90),
    (r"^SOT-223", 180), (r"^SOT-23", -90), (r"^SOT-89", 180), (r"^TSOT-23", 180),
    (r"^SOT-353", 180), (r"^SOT-363", 180), (r"^SOT-143", 180), (r"^SC-74-6", 180),
    (r"^LQFP-", 270), (r"^TQFP-", 270),
    (r"^SOP-4_", 0), (r"^SOP-(?!18_)", 270), (r"^SOP-18_", 0),
    (r"^TSSOP-", 270), (r"^SSOP-", 270), (r"^HTSSOP-", 270),
    (r"^HTSSOP-28-1EP_4.4x9.7mm*", 270),
    (r"^DFN-", 270), (r"^SOIC-", 270), (r"^SO-14", -90),
    (r"^SOIC127P798X216-8N", -90),
    (r"^VSSOP-8_3.0x3.0mm_P0.65mm", 270), (r"^VSSOP-8_", 180), (r"^VSSOP-10_", 270),
    (r"^VSON-8_", 270), (r"^TSOP-6", 270), (r"^UDFN-10", 270), (r"^USON-10", 270),
    (r"^TDSON-8-1", 270), (r"^WSON-8-1EP_6x5mm_P1.27mm", -90),
    (r"^CP_EIA-", 180), (r"^CP_Elec_8x5.4", 180), (r"^CP_Elec_8x10.5", 180),
    (r"^CP_Elec_6.3x7.7", 180), (r"^CP_Elec_8x6.7", 180), (r"^CP_Elec_8x10", 180),
    (r"^CP_Elec_10x10", 180),
    (r"^(.*?_|V)?QFN-(16|20|24|28|40)(-|_|$)", 270), (r"^RP2040-QFN-56", 270),
    (r"^Bosch_LGA-8_2x2.5mm_P0.65mm_ClockwisePinNumbering", 90),
    (r"^PowerPAK_SO-8_Single", 270), (r"^Diodes_PowerDI3333-8", 270),
    (r"^PUIAudio_SMT_0825_S_4_R*", 270),
    (r"^USB_C_Receptacle_HRO_TYPE-C-31-M-12*", 180),
    (r"^USB_C_Receptacle_XKB_U262-16XN-4BVC11", 0),
    (r"^ESP32-W", 270), (r"^Quectel_L80-R", 270),
    (r"^SW_DIP_SPSTx01_Slide_Copal_CHS-01B_W7.62mm_P1.27mm", -180),
    (r"^BatteryHolder_Keystone_1060_1x2032", -180),
    (r"^Relay_DPDT_Omron_G6K-2F-Y", 270), (r"^SW_SPST_B3", 90),
    (r"^Transformer_Ethernet_Pulse_HX0068ANL", 270),
    (r"^JST_GH_SM", 180), (r"^JST_PH_S", 180), (r"^TO-277", 90),
    (r"^PinHeader_2x05_P1\.27mm_Vertical", 90),
    (r"^LED_WS2812B-2020_PLCC4_2.0x2.0mm", 90),
)

# Runs inside the container, where pcbnew is importable. kicad-cli has no option
# for either of these: pads() gives the centroid JLCPCB mounts a part on, and a
# footprint on the back is turned to the angle seen from the back.
CPL_SCRIPT = """
import csv, sys, pcbnew

def centre(fp):
    pads = [p for p in fp.Pads()
            if p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH and p.IsOnCopperLayer()]
    if not pads:
        return fp.GetPosition()
    box = pads[0].GetBoundingBox()
    for pad in pads:
        box.Merge(pad.GetBoundingBox())
    return box.GetCenter()

board = pcbnew.LoadBoard(sys.argv[1])
origin = board.GetDesignSettings().GetAuxOrigin()
with open(sys.argv[2], "w", newline="") as handle:
    out = csv.writer(handle)
    out.writerow(["Designator", "Val", "Package", "Mid X", "Mid Y", "Rotation", "Layer"])
    for fp in sorted(board.Footprints(), key=lambda f: f.GetReference()):
        if fp.IsDNP():
            continue
        point = centre(fp)
        back = fp.GetLayer() != 0
        angle = fp.GetOrientation().AsDegrees()
        out.writerow([
            fp.GetReference(), fp.GetValue(), fp.GetFPID().GetLibItemName(),
            round(pcbnew.ToMM(point.x - origin.x), 6),
            round(pcbnew.ToMM(point.y - origin.y) * -1, 6),
            (180 - angle) % 360 if back else angle,
            "bottom" if back else "top",
        ])
"""


def export(repo, board, out):
    """Run every kicad-cli export into out, which is the only writable mount."""
    name = board.stem
    schematic = board.with_suffix(".kicad_sch")

    with tempfile.TemporaryDirectory() as home:
        def run(*args):
            subprocess.run(
                [
                    "docker", "run", "--rm",
                    "-v", f"{repo}:/work:ro",
                    "-v", f"{out}:/out",
                    "-v", f"{home}:/h",
                    "-w", "/work",
                    "-e", "HOME=/h",
                    "--user", f"{os.getuid()}:{os.getgid()}",
                    IMAGE, *args,
                ],
                check=True,
                stdout=subprocess.DEVNULL,
            )

        def kicad_cli(*args):
            run("kicad-cli", *args)

        # --subtract-soldermask is what the plugin used: silkscreen is clipped
        # where a pad opens the mask, so what reaches JLCPCB carries no silk on
        # a solderable pad.
        kicad_cli(
            "pcb", "export", "gerbers",
            "--layers", LAYERS,
            "--no-protel-ext", "--subtract-soldermask",
            "-o", "/out/gerber", str(board.relative_to(repo)),
        )
        kicad_cli(
            "pcb", "export", "drill",
            "--format", "excellon", "--excellon-units", "in",
            "--excellon-separate-th", "--generate-map", "--map-format", "pdf",
            "-o", "/out/gerber/", str(board.relative_to(repo)),
        )
        run(
            "python3", "-c", CPL_SCRIPT,
            str(board.relative_to(repo)), f"/out/{name}-CPL.csv",
        )
        kicad_cli(
            "sch", "export", "bom",
            "--fields", "Value,Reference,Footprint,LCSC",
            "--labels", "Comment,Designator,Footprint,LCSC",
            "--group-by", "Value,LCSC",
            "--sort-field", "Reference",
            "--ref-range-delimiter", "",
            "-o", f"/out/{name}-BOM.csv",
            str(schematic.relative_to(repo)),
        )


def rename_gerbers(gerber_dir, name):
    for layer, plugin_name in GERBER_NAMES.items():
        (gerber_dir / f"{name}-{layer}.gbr").rename(
            gerber_dir / f"{name}-{plugin_name}.gbr"
        )
    (gerber_dir / f"{name}-job.gbrjob").unlink(missing_ok=True)


def zip_gerbers(gerber_dir, archive):
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(gerber_dir.iterdir()):
            z.write(path, path.name)


def rewrite_bom(path):
    """Restate kicad-cli's BOM the way the order files in this repository read."""
    with open(path, newline="", encoding="utf-8") as handle:
        rows = list(csv.reader(handle))
    footprint = rows[0].index("Footprint")
    for row in rows[1:]:
        row[footprint] = FOOTPRINT_LIBRARY.sub("", row[footprint])
    # csv.writer quotes only what needs it and ends lines with CRLF
    with open(path, "w", newline="", encoding="utf-8") as handle:
        csv.writer(handle).writerows(rows)


def report_corrections(cpl_path):
    """Name the parts JLCPCB may mount at an angle other than the drawn one."""
    rules = [(re.compile(pattern), pattern, degrees)
             for pattern, degrees in ROTATION_CORRECTIONS]
    matched = {}
    with open(cpl_path, newline="") as handle:
        for row in csv.DictReader(handle):
            # the plugin keeps the rule whose match covers the most characters
            best = max(
                ((m.end() - m.start(), pattern, degrees)
                 for regex, pattern, degrees in rules
                 if (m := regex.search(row["Package"]))),
                default=None,
            )
            if best:
                matched.setdefault((row["Package"], best[1], best[2]), []).append(
                    row["Designator"]
                )
    for (footprint, pattern, degrees), designators in sorted(matched.items()):
        print(
            f"check rotation: {footprint} ({pattern}) is {degrees:+} degrees off "
            f"for JLCPCB on {', '.join(designators)}",
            file=sys.stderr,
        )


def main(argv):
    if len(argv) != 2:
        sys.exit(f"usage: {Path(argv[0]).name} <board.kicad_pcb>")

    repo = Path(
        subprocess.run(
            ["git", "-C", str(Path(argv[0]).resolve().parent),
             "rev-parse", "--show-toplevel"],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
    )
    board = Path(argv[1]).resolve()
    name = board.stem
    out = board.parent / "order"
    staging = out / "gerber"

    shutil.rmtree(out, ignore_errors=True)
    staging.mkdir(parents=True)

    export(repo, board, out)

    rename_gerbers(staging, name)
    zip_gerbers(staging, out / f"{name}-GERBER.zip")
    shutil.rmtree(staging)

    rewrite_bom(out / f"{name}-BOM.csv")

    report_corrections(out / f"{name}-CPL.csv")
    print(out)


if __name__ == "__main__":
    main(sys.argv)
