# Files of this search

`python3 check_results.py` recomputes every count and limit in the text from the tables here (standard library, one second). It does not search the TESS images again. That needs the program in `frozen/`, about 30 GB of free disk space per sector, and the galaxy table linked below.

| File | What it is |
|---|---|
| `candidates.csv` | The 22 candidates: place, time, brightness, nearest galaxy of the search, both blind verdicts, status, cause, and what the explanation rests on |
| `sectors.csv` | Chips, galaxies, brightenings and candidates of each sector |
| `chips.csv` | Each chip: days searched and the light of its galaxies, in units of the Milky Way, by the magnitude AT 2017gfo would reach there |
| `recall_by_camera.csv` | Injected signals and how many were found, by sector, camera and magnitude |
| `recall_by_magnitude.csv` | Share of injected signals found by magnitude, for the chart: the ten counted sectors, and sectors 58 and 59 before and after the stray-light correction |
| `stray_light_before_after.csv` | Sectors 58 and 59, each chip: the same injected signals searched with version 2 (before) and version 3 (after) |
| `stray_light_by_chip.csv` | The eight sectors searched with version 3: stray light on each chip, and whether it was corrected |
| `known_outbursts.csv` | The 11 known outbursts in the searched area |
| `reversed_data_test.csv` | The test with flipped data |
| `ztf_verdicts.csv` | Both ZTF runs: candidates, controls and comparison fields |
| `ztf_rest_area.py` | Maps the area ZTF does not rule out (approximate; needs the ZTF images and programs) |
| `limits.json` | The limits as numbers, written by `check_results.py` |
| `RULES_IN_ENGLISH.md` | The rules in short |
| `frozen/` | The frozen program and the rules in German, with the checksums of versions 2 and 3 |

Frozen in public before the searches they apply to: [version 2](https://github.com/GovNova/skydex/commit/170d4fd43f25466b6e22e8b28a0fa64e0a99d137) before sectors 56 and 57, [version 3](https://github.com/GovNova/skydex/commit/230bdd2d3ffedb76c64cf1a0766238aaebbc28f7) before sectors 71 and 80 to 86. The second link also holds the galaxy table (`galaxien_100mpc.npz`), too large for this folder.

## How the limit is computed
The light of the searched galaxies in the K band (Milky Way = 1), times the time searched, times the share of injected signals found at the magnitude AT 2017gfo (-15.8 in TESS) would have in each galaxy. That gives 124.6 effective Milky-Way-years out of 542.1. The limit is the one-sided 90% Poisson limit for the open candidates, divided by 124.6, times 1.16e7 such galaxies per cubic gigaparsec. Galaxies without a K magnitude do not count.

The limit by sky volume in `limits.json` is only there to compare with entries that count that way. It assumes that the whole area of each chip was searched. We looked only around catalogued galaxies, so for us it is too strict.

## Stray light can blind a search without a warning
In sectors 58 and 59 the search ran without an error and gave no candidate. It looked like a clean result. Only the injected signals showed that it was blind: at magnitude 17 to 17.5 it found 14% of them in sector 58 and none in sector 59. In sectors 56 and 57, searched with the same program, it was 69 and 71%.

**Cause.** Earth or Moon light at times floods the camera. Our program learns disturbances from the rim of each cutout and clips values beyond 20 times the usual scatter, so that single outliers do not spoil it. If the sky is calm most of the time and extremely bright for some of it, the clipping removes the very stray light that should be learned. It is then not subtracted and covers everything. Part of the problem was therefore our own program. Other programs that clip outliers before they model the background could have the same weakness; we did not test any.

**How to measure it.** This needs only the cutouts (array: cutout, time, y, x):

```python
rim = np.median(cutouts[:, :, rim_pixels], axis=2)        # rim_pixels: more than 6.2 pixels from the centre
rim = rim - np.median(rim, axis=1, keepdims=True)
scatter = 1.4826 * np.median(np.abs(rim), axis=1, keepdims=True)
share = np.median((np.abs(rim) > 20 * scatter).mean(axis=1))   # above 0.03: correct this chip
```

**The correction.** On chips above 3%, subtract `rim` from each cutout before the search, and reject brightenings within half a day of strong stray light. The code is in `frozen/laden.py` (`streulicht`, `randabzug`). Used on every chip it would cost 11 to 17% of the search power in calm sectors, so we use it only where it is needed.

**What it gained.** At magnitude 17 to 17.5, sector 58 went from 14 to 66% and sector 59 from 0 to 56%. Each comparison uses the same injected signals. These two sectors are the ones the correction was developed on, so the gain may look better than it would elsewhere. A fresh case is sector 71: all 12 chips exceeded 3%, they were searched only once, with the correction, and 58% were found. We have no number without the correction there.

**What to take from it.** Inject signals into every sector and chip, not into a sample. A found share borrowed from calm sectors would have counted sectors 58 and 59 as searched.

## Open candidates
- **J2300+3042 (sector 83):** ZTF has an image in the decisive window, but expected light would reach only 6.4 sigma; 8 are needed.
- **J0004+2047 (sector 84):** probably stray light. Of injected signals this strong, 5.8% measure as little starlight; our cut is 5%, and we did not move it.
- **J1605+6847 (sector 85):** ZTF took no image in the window.
- **J0434+7317 (sector 86):** ZTF took none in the decisive window.

Gamma-ray bursts (Fermi), gravitational-wave alerts (GraceDB), supernovae (TNS) and asteroids (SkyBoT, positions as seen from TESS) give no match for these four. The Fermi list shows no burst at all on some days; whether those are gaps was not checked.

## The two ZTF rules out
The ZTF rules are the ones [frozen for the 23 open events of the 69-sector search](https://github.com/GovNova/skydex/commit/b1ef5453178d5db173a0dfbbc0ddf273ef3b8c60). In both runs all 3 controls were confirmed, and none of the comparison fields (20 and 28) gave a source.
- **J0813+2239 (sector 71):** 97.1% of the search circle is ruled out. What remains clusters about 20 arcseconds south, at the nucleus of the galaxy that hosted the tidal disruption event AT 2019azh, which ZTF subtracts poorly. That galaxy is the one searched here, so a kilonova right at its nucleus is not ruled out. This is why we also give the limit with this candidate counted.
- **J1829+5020 (sector 81):** 98.6% is ruled out. What remains lies at the edge, about 34 arcseconds away, at the residue of a bright star.

## ATLAS was not used
We asked the ATLAS forced-photometry server for J0004+2047 on 1 January 2027 at 21:41 UTC. After 745 minutes the request was still at place 745. Twice it had fallen back in the queue, from place 552 to 1302 and from 464 to 913. We stopped there. J2300+3042 was never requested, nor were the candidates of the last five sectors. So ATLAS is "not queried", not "checked without a find". It would probably not have decided anything: at these magnitudes 8 sigma needs images reaching 19.8 to 20.8, and ATLAS reaches 19.8 at best.

## What else to know
- Sectors 58 and 59 were searched with version 2, found to be blinded by stray light, and then used to tune version 3. They do not count. Two candidates of sector 55, a tuning sector, stayed open and do not count either.
- The ten sectors were fixed before they were searched. The last five made the limit worse (705,000 before them). They stay in.
- Three explanations rest on measurements that are not in the frozen rules: J2215+0003 (sector 82, a step in two pixels), J2316+3826 (sector 84) and J0146+2647 (sector 85), both with too little starlight for their brightness.
- The explanations in sectors 56 and 57 rest on a test written after those two candidates were seen.
- The rules name no distance for a match with a known source. The largest we accepted is 3.6 arcseconds; a TESS pixel is 21.
- Both blind looks were done by AI models (Claude). They said yes to none of the 22 candidates. Of the injected signals mixed in, they said yes to 5 and 8 of 15 (sectors 82 to 84) and to 8 and 10 of 25 (sectors 71, 80, 81, 85, 86), so their "no" is weak evidence and explains nothing by itself. In sector 57 the second verdict was already readable when the first was written.
- Of the known outbursts in the searched area, two are known to fade by 0.2 magnitudes a day or more (ZTF19aakiygv in sector 81, ZTF20abrubfr in sector 83). Both passed. In sectors 56 and 57 the speed was not measured. A kilonova as we inject it fades by about 0.2 to 0.7 magnitudes a day. In a separate test during tuning, on faster real outbursts, 2 of 10 were found.
- The reversed-data test ran on sectors 54 to 59. It does not measure false alarms from things that only brighten, such as asteroids and stellar flares.
