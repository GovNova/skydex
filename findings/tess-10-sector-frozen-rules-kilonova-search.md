---
id: tess-10-sector-frozen-rules-kilonova-search
name: "No kilonova near galaxies in ten more TESS sectors, and how stray light can blind such a search"
batch_count: null
short_description: "No kilonova near galaxies in ten more TESS sectors, and how stray light can blind such a search unnoticed"
claim: "A search of ten TESS sectors around galaxies closer than 100 megaparsecs found no confirmed kilonova: of 22 candidates, 16 are explained, 2 are ruled out by ZTF images and 4 stay open. Kilonovae as bright as AT 2017gfo are rarer than 744,000 per cubic gigaparsec and year (90%, one-sided, open candidates counted), or 1,210,000 if our least certain exclusions are not accepted: a weak limit, more than 150 times above that of ASAS-SN. Stray light had silently blinded the search in two tuning sectors; a correction raised the share of injected signals found there from 14 to 66% and from 0 to 56% (magnitude 17 to 17.5)."
claim_type: null-result
kind: kilonova search
hunt: kilonovae-in-tess
uat:
  - Transient sources
  - Transient detection
  - Neutron stars
  - Time domain astronomy
moving: false
discoverer: "Henrik (@GovNova), with AI assistance (Claude)"
discovered_date: "2027-01-02"
viewer: data-plot
images:
  cutout: null
coords: null
identifiers: []
summary_rows:
  - label: Searched
    value: "10 TESS sectors, 118 camera chips"
    dim: "19,430 galaxy cutouts; sectors 56, 57, 71 and 80 to 86"
  - label: Result
    value: "no confirmed kilonova"
    dim: "22 candidates: 16 explained, 2 ruled out by ZTF, 4 open"
  - label: Limit for AT 2017gfo's brightness
    value: "< 744,000 per Gpc³ and year"
    dim: "90%, one-sided, 4 open counted; 863,000 and 1,210,000 with 5 and 8 counted; 214,000 if none counts"
  - label: Stricter limits of other surveys
    value: "ASAS-SN < 4,400; ZTF < 900 per Gpc³ and year"
    dim: "arXiv:2603.26871, arXiv:2104.06352"
  - label: Stray light, sectors 58 and 59
    value: "14 to 66% and 0 to 56% of injected signals found"
    dim: "before and after the correction, magnitude 17 to 17.5; used for tuning, not counted"
  - label: Injected signals found
    value: "78% at magnitude 15.5 to 16, 19% at 18.5 to 19"
    dim: "23,594 injected"
  - label: Known outbursts
    value: "7 of 11 passed every check"
    dim: "only two are known to fade fast (0.2 magnitudes a day or more); both passed"
reproduce:
  command: "python3 findings/code/tess-10-sector-frozen-rules-kilonova-search/check_results.py"
  files:
    - path: findings/code/tess-10-sector-frozen-rules-kilonova-search/recall_by_magnitude.csv
      label: The numbers in the chart
    - path: findings/code/tess-10-sector-frozen-rules-kilonova-search/README.md
      label: "What each file is, and every caveat"
    - path: findings/code/tess-10-sector-frozen-rules-kilonova-search/check_results.py
      label: "Recomputes the counts and limits (standard library, one second)"
    - path: findings/code/tess-10-sector-frozen-rules-kilonova-search/candidates.csv
      label: "The 22 candidates: place, time, verdicts, cause"
    - path: findings/code/tess-10-sector-frozen-rules-kilonova-search/ztf_verdicts.csv
      label: "ZTF verdicts, controls and comparison fields"
    - path: findings/code/tess-10-sector-frozen-rules-kilonova-search/limits.json
      label: "The limits as numbers, also at 95 percent"
    - path: findings/code/tess-10-sector-frozen-rules-kilonova-search/recall_by_camera.csv
      label: "Injected signals found, by sector, camera and magnitude"
    - path: findings/code/tess-10-sector-frozen-rules-kilonova-search/stray_light_before_after.csv
      label: "Sectors 58 and 59 before and after the stray-light correction, by chip"
    - path: findings/code/tess-10-sector-frozen-rules-kilonova-search/stray_light_by_chip.csv
      label: "Stray light on each chip of the other eight sectors"
    - path: findings/code/tess-10-sector-frozen-rules-kilonova-search/frozen/laden.py
      label: "Loads the images; measures and corrects stray light"
    - path: findings/code/tess-10-sector-frozen-rules-kilonova-search/chips.csv
      label: "Searched days and galaxy light of each chip"
    - path: findings/code/tess-10-sector-frozen-rules-kilonova-search/RULES_IN_ENGLISH.md
      label: "The rules in short"
    - path: findings/code/tess-10-sector-frozen-rules-kilonova-search/frozen/REGELN.md
      label: "The rules as frozen (German)"
    - path: findings/code/tess-10-sector-frozen-rules-kilonova-search/frozen/suchen.py
      label: "The search itself, as frozen"
  repo: "https://github.com/GovNova/skydex/tree/230bdd2d3ffedb76c64cf1a0766238aaebbc28f7/findings/tess-13-northern-sectors-kilonova-search/code"
  data_inputs: "TESS full-frame images, sectors 56, 57, 71 and 80 to 86, and 58 and 59 for the stray-light test (MAST); NED-LVS; ZTF difference images (IRSA)"
credit:
  observed_by: "NASA TESS; Zwicky Transient Facility"
  measured_by: "Henrik (@GovNova), with AI assistance (Claude), from public images"
  found_by: "Henrik (@GovNova), with AI assistance (Claude)"
data:
  survey: "TESS full-frame images; ZTF difference images"
  release: "TESS sectors 56, 57, 71 and 80 to 86"
  usage_rules: "Public data. Cite NASA/MIT/TESS and MAST, ZTF and IRSA, NED-LVS and Gaia DR3"
known_check:
  date: "2027-01-02"
  sources: ["Skydex", "arXiv", "Gaia DR3", "TNS", "ALeRCE (ZTF)", "SkyBoT", "Fermi GBM", "GraceDB"]
  result: "None of the ten sectors is among the 69 of tess-69-sector-kilonova-search-null or the 22 of tess-northern-equatorial-kilonova-limit. Some entries on chosen galaxies cover part of the same sectors, among them tyche-2026-kilonovae-tess-null (below 155,000), a stricter limit than ours. None of the four open candidates matches a known object, asteroid, gamma-ray burst or gravitational-wave alert."
reported_to: "not yet"
viewer_data:
  plot:
    made_from: {"file": "findings/code/tess-10-sector-frozen-rules-kilonova-search/recall_by_magnitude.csv", "x": "magnitude", "y": ["ten_counted_sectors", "sector_58_before", "sector_58_after", "sector_59_before", "sector_59_after"]}
    mode: "scatter"
    x_label: "Peak magnitude in TESS (fainter to the right)"
    y_label: "Injected signals found (%), ten counted sectors"
    series:
      - label: "Injected signals found (%), ten counted sectors"
        style: points
        points:
          [[15.75, 77.7], [16.25, 76.9], [16.75, 72.3], [17.25, 63.5], [17.75, 50.8], [18.25, 36.7], [18.75, 19.4]]
      - label: "Sector 58, before the correction"
        style: points
        points:
          [[15.75, 41], [16.25, 35.3], [16.75, 25], [17.25, 14.4], [17.75, 3.6], [18.25, 1.7], [18.75, 0.3]]
      - label: "Sector 58, after"
        style: points
        points:
          [[15.75, 76], [16.25, 74.7], [16.75, 75], [17.25, 66.3], [17.75, 55.9], [18.25, 36.9], [18.75, 23.3]]
      - label: "Sector 59, before the correction"
        style: points
        points:
          [[15.75, 1.9], [16.25, 0.9], [16.75, 0], [17.25, 0], [17.75, 0], [18.25, 0], [18.75, 0]]
      - label: "Sector 59, after"
        style: points
        points:
          [[15.75, 67.7], [16.25, 71.1], [16.75, 63.4], [17.25, 56.4], [17.75, 41.4], [18.25, 30.2], [18.75, 18.6]]
---

## Plain-language summary

When two neutron stars merge, the debris glows for a few days: a kilonova. We found none we can confirm near galaxies in ten sky fields of the space telescope TESS, and learned that stray light can blind such a search without any warning.

## Introduction

The search of 69 sectors in `tess-69-sector-kilonova-search-null` left others out, among them the ten used here. A search that finds nothing only counts if it could have seen something, so we tested that on every camera chip.

## Methods

A program looked for light that rises within a day and fades within days, near galaxies closer than 100 megaparsecs, and had to find 23,594 injected signals under the same checks. We published the rules before searching each sector that counts. They went through [three versions](https://github.com/GovNova/skydex/commit/230bdd2d3ffedb76c64cf1a0766238aaebbc28f7), tuned on four other sectors that do not count. Two AI models judged each candidate blind. We then checked catalogues, image shifts and ZTF images.

## Results

**Stray light blinds silently.** In sectors 58 and 59 the search ran without errors and reported no candidates, which looked clean. The injected signals showed it was blind:

| Found at magnitude 17 to 17.5 | Before | After correction |
|---|---|---|
| Sector 58 | 14% | 66% |
| Sector 59 | 0% | 56% |

Our noise filter clipped extreme values, and so failed to remove the stray light. The remedy: where the sky exceeds 20 times its usual scatter for more than 3% of the time, subtract the brightness of each cutout's rim first.

**No confirmed kilonova.** Of 22 candidates, 16 have an ordinary cause and ZTF rules out 2. The other 4 stay open, because ZTF had no image at the right time or none deep enough.

| Candidates counted | Limit per Gpc³ and year (90%) |
|---|---|
| 0 | 214,000 |
| **4, the open ones** | **744,000** |
| 5, with J0813+2239 | 863,000 |
| 8, with three explanations outside the frozen rules | 1,210,000 |

ZTF cannot exclude a kilonova at the nucleus of the galaxy next to J0813+2239, hence the third row.

## Discussion

Sectors 58 and 59 served to develop the correction, so its gain may be flattered, and they do not count. In sector 71, searched once with the correction on every chip, 58% were found.

The limit is weak: ASAS-SN and ZTF are far stricter. The four open flashes are no evidence for kilonovae, as about four false alarms are expected from a test with flipped brightness. Of 11 known outbursts, 7 passed. Two explanations, in sectors 56 and 57, rest on a test written after we had seen those candidates. The last five sectors made the limit worse, from 705,000, but were fixed beforehand and stay in.

ATLAS was not used: after more than 12 hours in its queue our first request still stood at place 745, so we stopped. Deeper images from the same nights could settle the open four.
