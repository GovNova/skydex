# The rules in short

The binding text is the German original, `frozen/REGELN.md`, and the program in `frozen/`. This is a summary.

**Which sectors count.** 56 and 57 with version 2 of the rules; 71 and 80 to 86 with version 3. Sectors 54, 55, 58 and 59 were used to tune the rules and do not count.

**Where we look.** Galaxies of NED-LVS out to 100 megaparsecs, at least 15 degrees from the plane of the Milky Way; camera chips with at least 10 such galaxies; up to 4 TESS pixels (84 arcseconds) from each galaxy.

**What a candidate must pass.**

| Check | Limit |
|---|---|
| Signal to noise | at least 8 |
| Likeness to the shape of a star | at least 0.75, and at least 0.5 a day later |
| Dark spot next to it (image motion) | at most 45% of the brightness |
| Motion (asteroid) | at most 0.9 pixels |
| Distance to a gap in the data | at least 1 day |
| Course of the brightness | fits a rise and decay better than a step, an arc or a short flash |
| Share of the course explained by that shape | at least 50% |
| Similar ups and downs at other times | at most half as strong |
| Bright foreground star (Gaia DR3) | none within 1.5 pixels that is 3.5 magnitudes brighter or more |
| Light in the central pixel | at most 60% of the 3x3 field |
| Strong stray light (corrected chips only) | none within half a day |
| Brightenings at the same time on the chip | at most 10% of the galaxies |
| Absolute magnitude at the galaxy's distance | not brighter than -17.5 |

**Controls.** At least 200 injected kilonovae per chip, magnitude 15.5 to 19, under the same checks. Known outbursts from ZTF, chosen before the sector is searched.

**How a candidate is judged.** Two blind looks, mixed with injected signals. Then known objects, image shift (`frozen/verschiebung.py`), then ZTF and ATLAS. Only a measurement or a known object explains a candidate. A "no" from looking at it does not. Anything else stays open, and every open candidate counts in the limit.

**How the rules changed.** Version 1 (31 December 2026) left 4 candidates in sector 55. Version 2 (1 January 2027) added the checks for a bright star and for a single pixel, with limits chosen after seeing the candidates of sectors 54 and 55. Version 3 (1 January 2027, 20:05 UTC) added the stray-light correction, after sectors 58 and 59 had been searched and almost no injected signal was found there, and the image-shift test, which was written after seeing the candidates of sectors 56 and 57.
