# HCal, ESA 2026 cosmic stand

Conditions for the HCal of the ESA 2026 cosmic stand. Bar ends follow the
ldmx-sw HCal map `Hcal/data/esa26/connections.csv` (`HcalDetectorMap.esa26()`).

## quality

HcalChannelQuality tables (`DetID,STATUS`, integer): one row per bad bar end
(HcalDigiID), ends without a row are good. Loaded by
`LDMX.Hcal.conditions.esa26_quality()`; `HcalDigiProducer` and
`HcalSingleEndRecProducer` drop the ends with `STATUS & quality_mask` when
`quality_name="HcalChannelQuality"` is set. In the digi a masked end does not
veto the other end of its bar (zero suppression otherwise keeps both ends or
none), and `HcalRecProducer` gives no rec hit for a bar with one end. Analysis
code outside `fire` can use `esa26_channel_status(run)`.

STATUS bits: 1 not read out, 2 dead, 4 no hits (ZS-masked or dead during a
run series), 8 bad ROC half (none so far).

The tables are made by `make_quality.py` from the ldmx-sw HCal map and the
short list `bad_list.csv` (HGCROC, channels, run range). Channels without a
bar end in the map (every 9th channel has no SiPM) are skipped.

- Not read out (STATUS 1): ROC1 before run 462 (added 18-Nov); planes 1 and 2
  (ROC0 and ROC2 channels 0-12, 36-48) in runs 230-964 (CHANNEL_OFF and
  ZS-masked from 02-Nov, back on 11-Dec before run 965).
- Dead (STATUS 2): ROC3 ch65 (plane 11, strip 9, end 1) in all runs;
  ROC3 ch64 (plane 11, strip 10, end 1) on and off until run 410, alive from
  run 426; ROC1 ch36-39 (J9-1, plane 10 end 0 strips 0-3) whenever ROC1 is
  read out; ROC0 ch40-42 (J10, plane 1 end 0 strips 4-6) since planes 1 and 2
  are back.
- No hits (STATUS 4): channels with less than 5% of their ROC's median hits for
  two or more runs in a row in the hit tables of runs 315-1165 (ROC0 ch22, 27;
  ROC2 ch27; ROC3 ch4, 7, 30, 40, 63, 67), over those runs. Most blocks follow
  run series, i.e. hot channels masked in the ZS readout. ROC1 ch27 (plane 12,
  strip 8, end 1) has no hits from run 879 (08-Dec ZS series, alive up to 877).
  Runs without hit tables (before 315, 965-980, 1074-1132) are not checked.

`index_v1_0_0.csv` has 52 run ranges; 114 of 256 ends are bad in runs
230-461, 53 to 57 in runs 462-964, 9 to 15 from run 965.
