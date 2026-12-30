# ESA 2026 run log

One row per run of the ESA 2026 cosmic stand in `runs.csv`.
Browse, sort and filter it at
https://ldmx-software.github.io/conditions-data/RunLog/esa26/
(`index.html` in this directory). GitHub also shows `runs.csv` as a searchable table.

## Columns

| Column | Content |
|---|---|
| `RUN` | Run number (`Run_N_YYYYMMDD_HHMMSS.dat`) |
| `START` | Start, local time (PST), `YYYY-MM-DD HH:MM`, from the file name |
| `MINUTES` | Run length (file close minus start) |
| `EVENTS` | Recorded events, if known |
| `SIZE_GB` | Raw file size |
| `STARTED_BY` | Username of who started the run (nw01 account) |
| `TS` | Trigger scintillator: `PT`, `ZS`, or empty if not read out |
| `ECAL` | Layers and mode, e.g. `L0-L3 PT` or `L1 ZS; L2-L3 PT`; empty if not read out |
| `HCAL` | ROCs and mode, e.g. `ROC0-3 PT`; empty if not read out |
| `TRACKER` | FEBs read out, e.g. `FEB0`; empty if not read out |
| `SAMPLES` | Samples per readout |
| `TRIGGER` | Trigger source, e.g. `HCal`, `1 kHz random`, `charge injection` |
| `REASON` | Why the run was taken (series name, test, calibration) |
| `NOTES` | Problems, settings, data quality |

`PT` = pass-through, `ZS` = zero-suppressed, `?` = not known. Separate parts
with `;` so the page shows them as separate tags.

## Adding a run

Append one line per run, in run order. Either

- edit `runs.csv` on GitHub (pencil icon) and paste the line, or
- open "Add a run" at the bottom of the page, fill in the fields, copy the
  generated line and paste it into `runs.csv`.

Fields with commas must be in double quotes (the page does this for you).

## Backfill

Runs 197 to 779 were filled on 04-Dec-2026: `START`, `MINUTES`, `SIZE_GB` from
the raw files on S3DF, `EVENTS` from the offline data-quality pass where it
ran. Which systems were read out comes from the run configuration stored at
the start of each raw file (`read out` where layers or mode are not known).
`STARTED_BY` comes from the raw file owner on the DAQ server where the file was
still there, and otherwise from how the run was started: runs from the GUI
software environment were taken by the TS (`eberzin`) or tracker
(`mgignac`) groups, headless runs by `tamasvami`. The rest is from the DAQ
run logs, scan logs, shift talks and analysis notes. Unknown
systems are `?`; other empty fields are unknown too. Please fill in what you know.

## Detector status condition

`status/` turns this log plus the supply history into the `DetectorStatus`
condition (ldmx-sw `LDMX.Conditions.esa26_status`): per run, one row per ECal
layer (EcalID layer, module 0, cell 0) and one each for HCal, TS and tracker
(subdetector ID only), with columns `HV` (1 on, 0 off, -1 unknown at run
start), `HV_V` (volts), `HV_CHANGED` (1 if the supply tripped or ramped during
the run) and `READOUT` (1, 0, or -1 for `read out` without layers).
`status/hv_runs.csv` holds the supply volts per run, reconstructed on
19-Dec-2026 from the HV hold, IV and power-up logs on the DAQ server. The
tracker was off in all runs. TS bias was not logged: up to run 1287 it is
inferred from pulses in the TS data (on = 53 V, read once before run 1134 and
assumed elsewhere), unknown (-1) in runs without TS readout, and off from run
1288. After adding
runs here and to `hv_runs.csv`, run `python3 status/make_status.py` and commit the output.
