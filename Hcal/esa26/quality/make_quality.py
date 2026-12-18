"""Make the HcalChannelQuality tables and index of the ESA26 HCal

python3 make_quality.py <ldmx-sw>/Hcal/data/esa26/connections.csv [version]

The rows of bad_list.csv (HGCROC, channels, run range) give their STATUS bits
to the bar ends the HCal map connects to those channels (unmapped channels,
e.g. every 9th one without a SiPM, have no bar end and are skipped). Every
run range with a different set of rows gets one table, identical tables
share a file.
"""

import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = 230  # first run of the ESA26 conditions


def hcal_digi_id(section, layer, strip, end):
    return (6 << 26) | (1 << 23) | (end << 19) | (section << 16) | (layer << 8) | strip


def channels(s):
    out = []
    for part in s.split(","):
        a, _, b = part.partition("-")
        out += range(int(a), int(b or a) + 1)
    return out


def main(connections, version="v1_0_0"):
    end_of = {}  # (ROC, channel) -> HcalDigiID
    for r in csv.DictReader(open(connections, newline="")):
        k = (int(r["HGCROC"]), int(r["RocChannel"]))
        end_of[k] = hcal_digi_id(int(r["Section"]), int(r["Layer"]), int(r["Strip"]), int(r["End"]))
    rows = list(csv.DictReader(line for line in open(f"{HERE}/bad_list.csv") if not line.startswith("#")))
    edges = sorted({FIRST} | {int(r["FIRST_RUN"]) for r in rows} | {int(r["LAST_RUN"]) + 1 for r in rows if r["LAST_RUN"] != "-1"})
    index, files = [], {}
    for i, first in enumerate(edges):
        last = edges[i + 1] - 1 if i + 1 < len(edges) else -1
        status = {}
        for r in rows:
            if int(r["FIRST_RUN"]) > first or (r["LAST_RUN"] != "-1" and int(r["LAST_RUN"]) < first):
                continue
            for ch in channels(r["CHANNELS"]):
                i_d = end_of.get((int(r["ROC"]), ch))
                if i_d is not None:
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
    for first, last, url in index:
        n = sum(1 for _ in open(f"{HERE}/{url}")) - 1
        print(f"runs {first}-{last}: {url}, {n} bad of {len(end_of)} ends")
    with open(f"{HERE}/index_{version}.csv", "w") as f:
        f.write("#   URLs are relative to the conditions base URL\nFIRST_RUN,LAST_RUN,RUNTYPE,URL\n")
        for first, last, url in index:
            f.write(f'{first},{last},"ANY","Hcal/esa26/quality/{url}"\n')


if __name__ == "__main__":
    main(*sys.argv[1:])
