"""Make the DetectorStatus tables and index of the ESA26 stand

python3 make_status.py [version]

Inputs next to this script: hv_runs.csv (volts of each supply at run start,
0 off, -1 unknown, from the supply logs on the DAQ server) and
../runs.csv (the run log, readout columns). One row per subsystem part:
ECal layers 0-3 (EcalID layer, module 0, cell 0), HCal, TS and tracker
(subdetector ID only). Columns:
  HV          1 on, 0 off, -1 unknown at run start
  HV_V        volts at run start (0 off, -1 unknown)
  HV_CHANGED  1 if the supply changed during the run (trip, ramp), else 0
  READOUT     1 read out, 0 not, -1 read out but layers not recorded
Every run range with the same rows gets one table, identical tables share a
file. Only runs in the run log get an entry.
"""

import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = [
    ("ECAL_L0", (5 << 26) | (0 << 17)),
    ("ECAL_L1", (5 << 26) | (1 << 17)),
    ("ECAL_L2", (5 << 26) | (2 << 17)),
    ("ECAL_L3", (5 << 26) | (3 << 17)),
    ("HCAL", 6 << 26),
    ("TS", 2 << 26),
    ("TRACKER", 8 << 26),
]
HV_COL = {
    "ECAL_L0": "ECAL_L0_V",
    "ECAL_L1": "ECAL_L1_V",
    "ECAL_L2": "ECAL_L2_V",
    "ECAL_L3": "ECAL_L3_V",
    "HCAL": "HCAL_V",
    "TS": "TS_V",
    "TRACKER": "TRK_V",
}


def ecal_layers(s):
    """ECal readout column -> {layer: READOUT}"""
    s = s.strip()
    if s == "":
        return {l: 0 for l in range(4)}
    if s == "?" or s == "read out":
        return {l: -1 for l in range(4)}
    on = set()
    for a, b in re.findall(r"L(\d)(?:-L(\d))?", s):
        on.update(range(int(a), int(b or a) + 1))
    return {l: int(l in on) for l in range(4)}


def plain(s):
    """readout column of a whole subsystem -> READOUT"""
    s = s.strip()
    return 0 if s == "" else (-1 if s == "?" else 1)


def main(version="v1_0_0"):
    # duplicate run numbers (297): the last row wins, as in the run log
    hv = {int(r["RUN"]): r for r in csv.DictReader(open(f"{HERE}/hv_runs.csv"))}
    log = {
        int(r["RUN"]): r for r in csv.DictReader(open(f"{HERE}/../runs.csv"))
    }
    tables = {}  # run -> rows
    for run in sorted(log):
        if run not in hv:
            print(f"run {run}: no HV record, skipped")
            continue
        h, r = hv[run], log[run]
        changed = h["CHANGED_IN_RUN"].split()
        ro = {f"ECAL_L{l}": v for l, v in ecal_layers(r["ECAL"]).items()}
        ro.update(HCAL=plain(r["HCAL"]), TS=plain(r["TS"]), TRACKER=plain(r["TRACKER"]))
        rows = []
        for name, detid in ROWS:
            v = float(h[HV_COL[name]])
            on = -1 if v < 0 else int(v > 0)
            chg = int(name in changed or (name == "TRACKER" and "TRK" in changed))
            rows.append((detid, on, v, chg, ro[name]))
        tables[run] = tuple(rows)

    out = f"{HERE}/{version}"
    os.makedirs(out, exist_ok=True)
    files = {}  # rows -> file name
    ranges = []  # [first, last, rows]
    for run, rows in tables.items():
        if ranges and ranges[-1][2] == rows:
            ranges[-1][1] = run
        else:
            ranges.append([run, run, rows])
    for first, last, rows in ranges:
        if rows not in files:
            files[rows] = f"status_r{first:04d}.csv"
            with open(f"{out}/{files[rows]}", "w") as f:
                f.write("DetID,HV,HV_V,HV_CHANGED,READOUT\n")
                for detid, on, v, chg, ro in rows:
                    f.write(f"0x{detid:08x},{on},{v:g},{chg},{ro}\n")
    with open(f"{HERE}/index_{version}.csv", "w") as f:
        f.write("#   URLs are relative to the conditions base URL\n")
        f.write("FIRST_RUN,LAST_RUN,RUNTYPE,URL\n")
        for first, last, rows in ranges:
            url = f"RunLog/esa26/status/{version}/{files[rows]}"
            f.write(f'{first},{last},"DATA","{url}"\n')
    print(f"{len(tables)} runs, {len(ranges)} ranges, {len(files)} tables")


if __name__ == "__main__":
    main(*sys.argv[1:])
