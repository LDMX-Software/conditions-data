"""Make the EcalChannelQuality tables and index of the ESA26 ECal

python3 make_quality.py <ldmx-sw>/Ecal/data/esa26/cell_map.csv [version]

Cells of module 0 in layers 0-3 without a channel in the cell map get
STATUS 1 (not read out). The rows of bad_list.csv add their STATUS bits to
the mapped cells of their channels. Every run range with a different set of
rows gets one table, identical tables share a file.
"""

import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROCID_OFFSET = {2: 0, 3: 10, 0: 20, 1: 30}  # layer -> logical ROC ID of pflib ROC 0
N_CELLS = 432  # HD module
FIRST = 230  # first run of the ESA26 ECal conditions


def ecal_id(layer, cell, module=0):
    return (5 << 26) | (layer << 17) | (module << 12) | cell


def channels(s):
    out = []
    for part in s.split(","):
        a, _, b = part.partition("-")
        out += range(int(a), int(b or a) + 1)
    return out


def main(cell_map, version="v1_0_0"):
    # (layer, ROC, channel) -> cell
    cell_of = {}
    for r in csv.DictReader(open(cell_map)):
        rocid = int(r["ROCID"])
        layer = {v: k for k, v in ROCID_OFFSET.items()}[rocid // 10 * 10]
        ch = int(r["ROC_ELINK_NUMBER"]) * 36 + int(r["ROC_ELINK_CHANNEL"])
        cell_of[(layer, rocid % 10, ch)] = int(r["CELLID"])
    mapped = {L: {c for (l, _, _), c in cell_of.items() if l == L} for L in ROCID_OFFSET}
    base = {ecal_id(L, c): 1 for L in ROCID_OFFSET for c in range(N_CELLS) if c not in mapped[L]}

    rows = list(csv.DictReader(line for line in open(f"{HERE}/bad_list.csv") if not line.startswith("#")))
    # run range boundaries
    edges = sorted({FIRST} | {int(r["FIRST_RUN"]) for r in rows} | {int(r["LAST_RUN"]) + 1 for r in rows if r["LAST_RUN"] != "-1"})
    index, files = [], {}
    for i, first in enumerate(edges):
        last = edges[i + 1] - 1 if i + 1 < len(edges) else -1
        status = dict(base)
        for r in rows:
            if int(r["FIRST_RUN"]) > first or (r["LAST_RUN"] != "-1" and int(r["LAST_RUN"]) < first):
                continue
            L, roc = int(r["LAYER"]), int(r["ROC"])
            for ch in channels(r["CHANNELS"]):
                if (L, roc, ch) not in cell_of:
                    print(f"  runs {first}-{last}: L{L} ROC{roc} ch{ch} has no cell, skipped")
                    continue
                i_d = ecal_id(L, cell_of[(L, roc, ch)])
                status[i_d] = status.get(i_d, 0) | int(r["STATUS"])
        key = tuple(sorted(status.items()))
        if key not in files:
            files[key] = f"{version}/quality_r{first:04d}.csv"
            os.makedirs(f"{HERE}/{version}", exist_ok=True)
            with open(f"{HERE}/{files[key]}", "w") as f:
                f.write("DetID,STATUS\n")
                for i_d, s in key:
                    f.write(f"0x{i_d:08x},{s}\n")
        if index and index[-1][2] == files[key]:  # same table, extend the range
            index[-1][1] = last
        else:
            index.append([first, last, files[key]])
        good = [N_CELLS - sum(1 for i_d in status if (i_d >> 17) & 0x3F == L) for L in range(4)]
        print(f"runs {first}-{last}: {files[key]}, good cells per layer {good}")
    with open(f"{HERE}/index_{version}.csv", "w") as f:
        f.write("#   URLs are relative to the conditions base URL\nFIRST_RUN,LAST_RUN,RUNTYPE,URL\n")
        for first, last, url in index:
            f.write(f'{first},{last},"ANY","Ecal/esa26/quality/{url}"\n')


if __name__ == "__main__":
    main(*sys.argv[1:])
