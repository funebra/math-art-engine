# FUNEBRA™ Engine Benchmark va12

pLabs Entertainment · 27 December 2026  
[Interactive report](https://funebra.github.io/math-art-engine/benchmarks/va12/) · [All percentage changes](FUNEBRA-va12-comparisons.csv) · [Results](FUNEBRA-va12-results.csv) · [Previous release](https://funebra.github.io/math-art-engine/benchmarks/va11/) · [Open Geometry98](https://plabsfill.com/engine/geometry98/)

## Did Geometry98 consistently beat Three.js at 600 BN?

**WebGL won four of six balanced comparisons on the 20 ms target.** It won all three rounds with accelerated Canvas 2D disabled and one round at the default setting. The new Canvas 2D preview won one comparison. The editable painter won none. A consistent lead required the **same renderer** to meet strictly more deadlines than Three.js in each of the six comparisons. There were no round ties. The test did not establish a consistent lead.

Across both settings, WebGL met **1,605 / 1,728 deadlines (92.88%)** and Three.js met **1,644 / 1,728 (95.14%)**. WebGL trailed by 2.26 percentage points overall. It gained 14 intervals in its four winning comparisons and lost 53 in the other two. The published va11 WebGL result was 560 / 576 (97.22%), a decline of 4.34 percentage points in va12. The unchanged Three.js control declined by 3.82 percentage points.

**WebGL submitted work faster in all six comparisons.** Its median submission took 0.10 ms in each round, compared with 0.30–0.40 ms for Three.js. Pooling raw samples gives 0.10 vs 0.30 ms in each setting, a 66.67% reduction. This measures the synchronous time spent updating coordinates and handing off drawing. The browser and graphics system still have work to do afterward. Timer resolution is 0.1 ms in the recorded samples.

**All 1,598,400 sampled Geometry98 positions passed** across the 72 balanced Geometry98 cases. These are repeated measurements of 37 phases and 600 points. Each axis was within 0.001 logical pixel of an independent Python calculation. Every closed-cycle and screen test passed. The [additional 1° check](sweep-checks.json) tested 649,800 XYZ triplets and checked all 94,633,984 pixel sites across 361 Canvas frames. This establishes 100% agreement within the stated tolerance on these tests. It cannot prove equality for every possible construction.

## Balanced comparisons with Three.js

Each cell for a round gives the number of callback intervals of 20 ms or less out of 288. The total is out of 864. Each row represents one fixed rendering method. We kept every measured block, including slow ones. On-time differences are percentage points (pp).

| Setting | Renderer | Round 1 | Round 2 | Round 3 | Total | On time | vs Three.js | Blocks W / T / L |
| --- |  ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | Editable BN | 251 | 257 | 216 | 724 | 83.80% | -12.04 pp | 2 / 0 / 10 |
| Default | WebGL 2 | 260 | 281 | 240 | 781 | 90.39% | -5.44 pp | 5 / 2 / 5 |
| Default | Canvas 2D | 283 | 277 | 248 | 808 | 93.52% | -2.31 pp | 5 / 0 / 7 |
| Default | Three.js | 284 | 275 | 269 | 828 | 95.83% | — | — |
| CPU Canvas 2D | Editable BN | 212 | 209 | 219 | 640 | 74.07% | -20.37 pp | 2 / 0 / 10 |
| CPU Canvas 2D | WebGL 2 | 287 | 261 | 276 | 824 | 95.37% | +0.93 pp | 6 / 2 / 4 |
| CPU Canvas 2D | Canvas 2D | 277 | 237 | 258 | 772 | 89.35% | -5.09 pp | 4 / 1 / 7 |
| CPU Canvas 2D | Three.js | 282 | 260 | 274 | 816 | 94.44% | — | — |

Each setting includes twelve paired blocks. Block wins, ties and losses compare the count within each 72-interval block. The six round comparisons above use the sum across four blocks. In the first default round, the second WebGL block missed 25 deadlines. We kept this observation. WebGL’s lead in the second CPU Canvas round was one interval. The test clock approaches 60 Hz and these results are sensitive to scheduling.

## Additional low-latency WebGL experiment

After the first series we tried a different WebGL presentation option to address missed deadlines. The [eligibility check](latency-checks.json) confirmed that Chromium honored `desynchronized: true` and that all 600 points appeared in each of three screenshots. We then repeated the entire four-renderer schedule three times under each setting with this one context change. The [alternative initialization](low_latency.py) happens before the first draw, outside timing. The three other implementations were unchanged. We kept both series separate. The low-latency option is experimental. The published editor uses the standard WebGL context.


| Setting | Renderer | Round 1 | Round 2 | Round 3 | On time | vs Three.js | Median, ms |
| --- |  ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | Editable BN | 262 | 229 | 267 | 87.73% | -11.11 pp | 2.00 |
| Default | Low-latency WebGL | 270 | 282 | 280 | 96.30% | -2.55 pp | 0.10 |
| Default | Canvas 2D | 271 | 263 | 280 | 94.21% | -4.63 pp | 1.40 |
| Default | Three.js | 285 | 283 | 286 | 98.84% | — | 0.40 |
| CPU Canvas 2D | Editable BN | 248 | 257 | 248 | 87.15% | -11.34 pp | 2.20 |
| CPU Canvas 2D | Low-latency WebGL | 276 | 283 | 277 | 96.76% | -1.74 pp | 0.10 |
| CPU Canvas 2D | Canvas 2D | 276 | 247 | 284 | 93.40% | -5.09 pp | 1.30 |
| CPU Canvas 2D | Three.js | 281 | 286 | 284 | 98.50% | — | 0.30 |

Low-latency WebGL won 0, tied 0 and lost 6 comparisons with the fresh Three.js control. Each round column counts on-time intervals out of 288. This second series adds 6,912 intervals and 2,131,200 checked XY samples. [First](low1), [second](low2) and [third](low3) folders include all observations. The standard and low-latency rounds ran sequentially so background load may also influence the difference.

## Balanced va11 to va12 changes

The published va11 run used one balanced round per setting. The new run uses three, pooled from raw intervals. Each version of the editable painter and WebGL preview is compared with its predecessor. Canvas 2D is new. Its comparison uses the prior point preview, WebGL, so it describes a change of rendering method. The unchanged Three.js control also moved. A difference across sessions alone cannot identify the effect of code changes.

| Setting | Renderer | va11 → va12 on time | Change | Callback rate change | Median update, ms | Time saved |
| --- |  ---: | ---: | ---: | ---: | ---: | ---: |
| Default | Editable BN | 92.71% → 83.80% | -8.91 pp | -13.47% | 3.55 → 2.10 | +40.85% |
| Default | WebGL 2 | 96.18% → 90.39% | -5.79 pp | -11.51% | 0.20 → 0.10 | +50.00% |
| Default | Canvas 2D | 96.18% → 93.52% | -2.66 pp | -3.53% | 0.20 → 1.40 | -600.00% |
| Default | Three.js | 98.61% → 95.83% | -2.78 pp | -6.56% | 0.30 → 0.30 | +0.00% |
| CPU Canvas 2D | Editable BN | 88.89% → 74.07% | -14.81 pp | -25.28% | 3.40 → 2.10 | +38.24% |
| CPU Canvas 2D | WebGL 2 | 98.26% → 95.37% | -2.89 pp | -4.69% | 0.10 → 0.10 | +0.00% |
| CPU Canvas 2D | Canvas 2D | 98.26% → 89.35% | -8.91 pp | -11.14% | 0.10 → 1.50 | -1400.00% |
| CPU Canvas 2D | Three.js | 99.31% → 94.44% | -4.86 pp | -8.19% | 0.30 → 0.30 | +0.00% |

Rate change is 100 × (new rate / old rate − 1). Time saved is 100 × (1 − new time / old time). Negative savings mean a longer submission. Percentage-point changes and relative changes are computed before rounding. The [comparison table](FUNEBRA-va12-comparisons.csv) includes both kinds of on-time change and separate denominators.

## Same-session controls at 600 BN

The two primary runs also measured the exact va11 code on the same host as va12. These measurements used the primary schedule of three trials of 72 intervals in one page for each case. They are separate from the balanced test.

| Setting | Renderer | Fresh va11 → va12 | Change | Callback rate change | Median update, ms | Time saved |
| --- |  ---: | ---: | ---: | ---: | ---: | ---: |
| Default | Editable BN | 87.96% → 91.67% | +3.70 pp | +1.23% | 3.50 → 2.00 | +42.86% |
| Default | WebGL 2 | 98.61% → 89.35% | -9.26 pp | -20.51% | 0.10 → 0.10 | +0.00% |
| Default | Canvas 2D | 98.61% → 96.76% | -1.85 pp | -3.07% | 0.10 → 1.10 | -1000.00% |
| CPU Canvas 2D | Editable BN | 94.91% → 91.20% | -3.70 pp | -9.38% | 2.70 → 1.80 | +33.33% |
| CPU Canvas 2D | WebGL 2 | 97.69% → 96.30% | -1.39 pp | -1.77% | 0.10 → 0.10 | +0.00% |
| CPU Canvas 2D | Canvas 2D | 97.69% → 93.98% | -3.70 pp | -11.51% | 0.10 → 1.50 | -1400.00% |

## Primary results for all engines

Each column shows the percentage of callback intervals no longer than 20 ms. CPU denotes the second browser configuration with accelerated Canvas 2D disabled. WebGL used SwiftShader in both configurations.

| Implementation | Default 36 | Default 201 | Default 600 | CPU 36 | CPU 201 | CPU 600 |
| --- |  ---: | ---: | ---: | ---: | ---: | ---: |
| Geometry98 va12 editable | 91.67% | 96.30% | 91.67% | 94.91% | 98.61% | 91.20% |
| Geometry98 va12 WebGL | 98.61% | 99.07% | 89.35% | 95.83% | 99.07% | 96.30% |
| Geometry98 va12 Canvas 2D | 69.44% | 99.54% | 96.76% | 98.15% | 98.15% | 93.98% |
| Geometry98 va11 editable | 96.76% | 98.61% | 87.96% | 95.37% | 98.61% | 94.91% |
| Geometry98 va11 WebGL | 95.37% | 98.15% | 98.61% | 96.76% | 98.61% | 97.69% |
| Three.js | 98.15% | 99.07% | 99.54% | 96.30% | 97.22% | 99.54% |
| FUNEBRA Atari | 98.61% | 95.37% | 4.63% | 97.69% | 90.74% | 21.30% |
| p5.js | 44.44% | 41.20% | 10.19% | 88.89% | 93.52% | 94.44% |
| GeoGebra Classic | 98.61% | 41.67% | 5.56% | 96.30% | 98.15% | 73.15% |
| TouchDesigner | — | — | — | — | — | — |

Across 54 primary cases we measured 11,664 intervals and 557,442 XY positions. All coordinates, closure tests and screen coverage checks passed. The archive includes 108 screenshots and 16 OBJ point clouds. Each of the two separate balanced series adds 6,912 intervals and 2,131,200 position tests, including the Three.js control. There are 25,488 distinct timed intervals and 4,819,842 sampled positions across all three sets of tests. The combined rows in the results CSV summarize existing intervals. Exclude these summary rows when adding counts.

The largest absolute axis errors at 600 points in the balanced XY comparison were approximately 0.000500 px for editable BN, 0.00001524 px for WebGL and 2.85 × 10⁻¹⁴ px for the Canvas input buffer. Every editable coordinate matched va11 as serialized. Geometry98’s uploaded Float32 data matched the Three.js coordinate arrays at all 37 phases. Canvas input doubles matched the p5.js vectors. The screenshots are checked separately because the brushes rasterize differently.

TouchDesigner was unavailable on this Linux software-rendered host. The [native script](touchdesigner.py) passed a syntax check. A missing measurement receives no score. pLabs conducted the tests. No vendor or independent laboratory has certified these results.

## Use the editor

1. Open [Geometry98](https://plabsfill.com/engine/geometry98/). Choose **BN preview · va12** to open the 600-point figure eight. Select **Canvas 2D** or **WebGL 2**. The preview keeps the current BN elements editable. **Pause**, **Resume** and **Close** affect the preview only.
2. **Read X/Y/Z** uses the current supported expressions and fixed RGB color. The preview retains Z and displays an XY projection with flat dots. The 512 × 512 demonstration advances by one degree per step. In an expression, `phase` is in radians and `pointCount` is the sweep length. For animation, use X `(256+190*Math.sin(2*Math.PI*(o-1)/pointCount+phase))+"px"` and Y `(256+142*Math.sin(2*phase-4*Math.PI*(o-1)/pointCount))+"px"`.
3. **Paint frame** draws a complete supported sweep in the editable pool. To draw BN1 through BN600, set Steps 1, start 0 and end 599. The original loop tests the previous point before advancing. BN0 stays in place. For a static example set X to `(256+190*Math.sin(2*Math.PI*(o-1)/600))+"px"` and Y to `(256-142*Math.sin(4*Math.PI*(o-1)/600))+"px"`. Use a quoted glyph and fixed CSS color. **PaintV..X** retains the original 100 ms delay per step and handles custom expressions.

## What changed in Geometry98

The [renderer](native/render-va12.js) computes pure index-dependent arithmetic once per construction in double precision, without changing operator order. It recalculates phase-dependent values at every update. It stores no sequence of frames. The editable painter reuses the style references and checks for external mutations between sweeps. It retains va11’s rounding-boundary readback, original hooks and the va01 fallback. WebGL writes directly to the Float32 upload buffer. The Canvas path draws into a reusable ImageData buffer and uploads the bounds covering the previous and current dots.

The [upgrade utility](lab/editor.py) replaces just the deferred va11 renderer tag with a SHA-384 integrity-checked va12 tag. It accepts the pinned va11 editor or the exact upgraded page. The va01 fallback remains installed. Run `python3 lab/editor.py previous.htm candidate.htm` against the pinned editor. Restore the complete va11 page to revert.

The [full editor checks](editor-checks.json) cover reload, 600 textured spheres, XYZ, phase aliases, 1:2 synchronization, brush invalidation, BN0, single-BN editing, the preview selector and the original paint controls. These offline checks exclude network services. Place the original JS dependencies listed in that record in an assets folder beside the pinned editor and run `python3 lab/test_editor.py index.htm assets checks.json`. Both installed renderer scripts are bundled locally. [Record checks](record-checks.json) cover 22,200 normal records and 600 half-pixel boundary cases against both va01 and va11. The [sweep check](lab/sweep.py) compares independent XYZ calculations at every whole degree and verifies every Canvas pixel against the expected 3 × 3 footprint derived from the submitted doubles.

## Reproduce the run

Open `index.html` offline to explore these results. The following commands start in the folder containing this README. Verifying the stored timings, coordinates and OBJ results needs Python 3.10+ and its standard library.

```sh
python3 score.py data --check
python3 score.py canvas --check
```

For a new measurement, use Linux x86-64 with Node 24, npm 11, Python 3.12 and the shared libraries needed by headless Chromium. Use an otherwise idle machine. Version pins are in the lockfile and requirements. The commands create new output folders and refuse to overwrite a run.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
npm ci --ignore-scripts --no-audit --no-fund
python3 verify.py
python3 lab/check_records.py
python3 lab/sweep.py
python3 lab/latency.py
for i in 1 2 3; do python3 paired.py pair$i --check; done
python3 run.py --smoke --out measurements/smoke
for i in 1 2 3; do python3 paired.py measurements/pair$i; done
python3 run.py --out measurements/default
python3 run.py --cpu-canvas --out measurements/cpu
# Run the following only if both latency checks were eligible
for i in 1 2 3; do python3 low_latency.py measurements/low$i; done
python3 score.py measurements/default --check
python3 score.py measurements/cpu --check
```

The scripts refuse to reuse an output folder. To reconstruct this release, run one series at a time. The smoke test checks startup, point data, a pair of screen captures and export at 201 points. It omits full timing trials. The full runs take several minutes. Any new results belong with the machine, browser, settings and date that produced them.

The runner downloads the [pinned GeoGebra Math Apps bundle](https://download.geogebra.org/installers/5.4/geogebra-math-apps-bundle-5-4-940-0.zip), checks its SHA-256 and caches it locally. GeoGebra software is provided separately under [its terms](https://www.geogebra.org/license). The browser fixture uses only loopback resources. Npm provides Chromium, p5.js and Three.js. No vendor installers are included in this folder. Other systems may use a local executable through `CHROMIUM_PATH` or install Playwright Chromium with `python3 -m playwright install chromium` on non-Linux-x64 hosts. Record such runs separately.

## Versions and scope

| Implementation | What ran |
| --- | --- |
| [Geometry98](https://plabsfill.com/engine/geometry98/) | Math-Art build of 27 December 2026. The original RC-01.2 painter, BN properties, cycle helper and va01 are present in all Geometry98 cases. The fresh controls load the published va11 script. The other Geometry98 cases load va12 and use editable BN, WebGL 2 or Canvas 2D. |
| [FUNEBRA Atari](https://plabsfill.com/bluetooth/theme/LS110600/atari2026va12.htm) | The archived va12 paint function drives this case. |
| [p5.js 2.4.0](https://github.com/processing/p5.js/releases/tag/v2.4.0) | Instance mode, one retained vector per point, a white canvas and one Canvas 2D point call per vertex. |
| [GeoGebra Classic web](https://geogebra.github.io/docs/reference/en/GeoGebra_Apps_API/) | The official Classic applet reported 5.4.940.0. A single phase parameter drives dependent point objects. Its graphics view uses the opposite vertical axis, corrected on readback. |
| [Three.js r188](https://github.com/mrdoob/three.js/releases/tag/r188) | One dynamic Float32 position buffer, one Points draw, an orthographic camera and WebGL 2 via SwiftShader. |
| [TouchDesigner 2025.33550](https://derivative.ca/UserGuide/Release_Notes) | Separate Script SOP test targeting this build. No native observation yet. |

The browser host was Linux x86-64 with an AMD EPYC 9V74 CPU, nine logical CPUs visible to Python, Chromium 143.0.7499.0, Python 3.12.16 and Playwright 1.62.0. The baseline uses `--use-angle=swiftshader` and `--enable-unsafe-swiftshader` for the isolated local workload. The repeat adds `--disable-accelerated-2d-canvas`. Do not infer hardware GPU performance from these results.

The original FUNEBRA function bodies are retained under [native](native). Run `python3 lab/sources.py` to check them against the public pages while those builds remain available. It rejects changed pages. The comparison uses the archived functions even if the sites subsequently change.

## Test design

- Each implementation draws black points on a white 512 × 512 viewport at device pixel ratio 1. Nominal dots are about 3 px wide. Rasterization and brush coverage differ. Counts 36, 201 and 600 test a small construction, a typical circle-sized pool and the shared FUNEBRA ceiling. This measures scaling through 600 points. It does not establish a maximum for any other engine.
- For zero-based point j, angle a = 2πj/N and phase φ = 2πf/36, X = 256 + 190 sin(a + φ), Y = 256 + 142 sin(2φ − 2a). Screen Y increases downward. The two temporal frequencies have ratio 1:2. Shapes change as the points move through the cycle.
- Both editable Geometry98 versions use the complete-frame API and generate one record per point with a fresh index for every sweep. Atari uses its original `mvx()` routine with deliberate waits drained immediately, as in va01. The WebGL preview and Three.js each compute every coordinate, update a point buffer and submit one draw. The same test advances all adapters by 10° per callback. The full editor, textured spheres and independent clocks stay outside the timed scene.
- We separately restored the original delays for a 36-point sweep per engine and configuration. Geometry98 requested 100 ms per step and Atari requested 1 ms. The harness observed completion on the next animation callback. These waits are excluded from the comparison.
- In the balanced test each round uses four fresh pages per renderer in each setting. The same Williams design as va11 places each renderer in each position once and every ordered pair in adjacent slots once. The former va01 slot runs the new Canvas 2D preview. The other three slots retain editable BN, Three.js and the WebGL preview. The second setting reverses block order. The schedule, warm-up, sample size and threshold are fixed before measurement. Each round uses a new browser process per setting.
- A fresh page and context are used per implementation and size. The six central cases run consecutively in a rotating order, reversed in the second configuration. The observations preserve the order. Three consecutive trials per page each warm up for 18 updates and measure 72 more. Initial loading, geometry setup, screen captures and export occur outside the timed trials. The browser receives one update per requestAnimationFrame callback. Every trial advances 10° per update for two cycles.
- **On-time percentage** = 100 × (number of adjacent animation timestamps at most 20 ms apart) / number of intervals. The threshold is the nominal Geometry98 phase tick, equivalent to a 50 Hz target. Counts measure browser scheduling. Callback timestamps cannot prove that each frame reached the display.
- **Calls per second** = 1,000 × interval count / sum of gaps in ms. The CSV column `fps` holds this callback rate. The 95th percentile uses nearest rank. Median submit time measures synchronous update and draw dispatch, excluding deferred GPU work. Hardware, runtime load and rendering conventions vary. Each trial percentage is available to show variability.
- **Memory** is the CDP Runtime.getHeapUsage usedSize difference between the initialized test and the loaded empty harness, after explicit garbage collection at both points. The report uses MiB. JS heap alone cannot establish total memory efficiency.
- **Position accuracy** checks 37 phases including the return to 360°, separately from the timed loop. The largest per-axis error must be ≤ 0.001 logical px. Readback uses CSS positions, p5 vectors, GeoGebra coordinates, the WebGL point buffer, Three.js source positions or the Canvas input array. Closure compares the last position of each point with its initial value.
- **Screen coverage** checks the rendered images at 0° and 50° for a pixel darker than 128/255 within a 3 px radius of each center. A shared pixel can satisfy overlapping points. We also count dark pixels outside all radii. All expected centers had a hit. The archives include the original captures for all sizes and both settings.
- **XYZ interchange** uses a separate 201-point sample with Z = 60 cos(3a). Eight measured builds retained all 201 XYZ triplets to 0.001 per axis through the same eight-decimal OBJ point writer and reader. Geometry98 uses its Z field, GeoGebra creates 3D points, p5 uses vectors and Three.js uses its buffer. Atari’s tested path outputs only XY. This checks data fidelity. Native exporter speed, mesh validity and printability are untested.

## Files and audit

[Default](data) and [CPU Canvas](canvas) each contain `frames.csv`, `observations.json`, `scores.json`, `scores.csv`, compressed position arrays, PNGs and OBJ point clouds. Each compressed JSON file has shape [37 phases][N points][2 coordinates]. The `checks` array stores phase number, count within tolerance and worst axis error. Use `python3 verify.py` to verify the report against both raw runs and all captures. The [reference files](reference) are copied directly from the [published va11 commit](https://github.com/funebra/math-art-engine/tree/e070f55705ae245a19a7ea0981ca2f5d10a6a075/benchmarks/va11). Each of [round one](pair1), [round two](pair2) and [round three](pair3) contains every raw interval, the order, screen coverage at 50°, counts, and coordinate digests checked against the primary arrays. The additional latency diagnostic checks support and screen coverage outside the scored runs. The unchanged OBJ comment and optional TouchDesigner script retain the va00 protocol names. To refresh the offline snapshot from the same score files, run `python3 lab/snapshot.py`. That script rewrites the snapshot and both CSV tables. The written interpretations in this report describe the December measurements.

## Native TouchDesigner lane

On a supported Windows or macOS GPU host with TouchDesigner, start a new empty project and save it in a writable folder. Put [touchdesigner.py](touchdesigner.py) into a new Text DAT under /project1 and run the DAT once. The script creates a new [Script SOP](https://derivative.ca/UserGuide/Script_SOP) and its callback, then writes a new folder containing the observed build, point readbacks, trial cook durations, XY and closure percentages and an OBJ test. Review the saved JSON before comparing correctness. The script times forced SOP cooks only. Keep those numbers separate from the browser callback table. No network upload occurs.
