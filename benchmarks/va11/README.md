# FUNEBRA™ Engine Benchmark va11

pLabs Entertainment · 27 December 2026  
[Interactive report](https://funebra.github.io/math-art-engine/benchmarks/va11/) · [Changes from va01 and Three.js](FUNEBRA-va11-comparisons.csv) · [All scores](FUNEBRA-va11-results.csv) · [Published va01](https://funebra.github.io/math-art-engine/benchmarks/va01/) · [Open Geometry98](https://plabsfill.com/engine/geometry98/)

## Did Geometry98 outperform Three.js at 600 BN?

**In the default primary run, the editable va11 painter met the 20 ms target in 211 of 216 intervals (97.69%). Three.js met it in 206 (95.37%).** Geometry98 led by 2.31 percentage points and averaged 4.04% more callbacks per second. These are first-party measurements on one software-rendered host. Small leads near a 60 Hz refresh ceiling are sensitive to scheduling.

Three.js took 0.40 ms to submit a median update, compared with 3.10 ms for the editable va11 painter. The optional va11 WebGL preview took 0.20 ms. The latter draws a single cloud of flat points. It does not update the 600 individual DOM elements. The editable painter updates their positions, appearance and legacy records. We report each implementation separately throughout.

### Lead over Three.js in percentage points

A positive value means Geometry98 recorded more on-time intervals. The primary run uses 216 intervals per case. The repeat uses 288 new intervals per case and rotates the test order evenly.

| Canvas setting | Painter | Primary | Balanced repeat |
| --- | --- | ---: | ---: |
| Default | Geometry98 va11 editable | +2.31 pp | -5.90 pp |
| Default | Geometry98 va11 WebGL | -1.85 pp | -2.43 pp |
| CPU Canvas 2D | Geometry98 va11 editable | +11.11 pp | -10.42 pp |
| CPU Canvas 2D | Geometry98 va11 WebGL | +12.04 pp | -1.04 pp |

Three.js led both rotating-order repeats on timing. The va11 WebGL preview took less time to submit a median update than Three.js in both primary runs and both repeats. These results do not establish a general speed advantage for either engine.

## Geometry98 with 600 BN compared with published va01

The editable painter is the direct successor to va01. The WebGL figures show the cost of choosing a point-only preview for the same coordinates. Percentage changes use unrounded observations. Change in on-time share is measured in percentage points. Rate gain is 100 × (new rate / old rate − 1). Submission time saved is 100 × (1 − new time / old time).

| Canvas | va11 painter | On time, va01 → va11 | Change | Callbacks/s, va01 → va11 | Rate gain | Median update, va01 → va11 | Time saved |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | Editable BN | 96.76% → 97.69% | +0.93 pp | 56.105 → 58.121 | +3.59% | 5.90 → 3.10 ms | 47.46% |
| Default | WebGL preview | 96.76% → 93.52% | -3.24 pp | 56.105 → 55.862 | -0.43% | 5.90 → 0.20 ms | 96.61% |
| CPU Canvas 2D | Editable BN | 76.85% → 96.30% | +19.44 pp | 42.631 → 56.847 | +33.34% | 7.75 → 4.00 ms | 48.39% |
| CPU Canvas 2D | WebGL preview | 76.85% → 97.22% | +20.37 pp | 42.631 → 58.380 | +36.94% | 7.75 → 0.20 ms | 97.42% |

The original va01 data and an in-session rerun are available in the comparison CSV. The archived and fresh va01 default results differ by 15.28 percentage points. This variation is larger than the five-interval lead over Three.js in the default primary run. Avoid causal claims from a single change in callback timing.

**Accuracy.** Each va11 renderer passed all 44,400 checked 600-point XY samples across both primary settings using a tolerance of 0.001 logical pixel per axis. The maximum absolute axis error was 0.0004998931 px for the editable painter and 0.0000152362 px for WebGL. All 37 phases from the editable painter matched both va01 references byte for byte. The WebGL coordinate arrays read from the actual graphics buffer matched Three.js’s Float32 arrays byte for byte. The independent Python check includes closure at 360°. Sampled agreement does not guarantee exact real-number identity for arbitrary constructions.

## Percentage of intervals within 20 ms

Each cell represents three trials of 72 intervals. Both runs use SwiftShader software WebGL. The last three columns use Chromium with accelerated Canvas 2D disabled. Each renderer was measured anew in each column.

| Implementation | Default 36 | Default 201 | Default 600 | CPU 36 | CPU 201 | CPU 600 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Geometry98 va11 editable | 97.69% | 93.52% | 97.69% | 96.30% | 98.61% | 96.30% |
| Geometry98 va11 WebGL | 97.22% | 99.07% | 93.52% | 95.37% | 99.54% | 97.22% |
| Geometry98 va01 rerun | 99.07% | 82.87% | 81.48% | 97.69% | 99.07% | 65.28% |
| Three.js | 99.07% | 98.61% | 95.37% | 100.00% | 99.07% | 85.19% |
| FUNEBRA Atari | 95.83% | 79.63% | 5.09% | 95.83% | 78.24% | 6.48% |
| p5.js | 65.74% | 28.24% | 6.94% | 82.87% | 93.98% | 97.22% |
| GeoGebra Classic | 98.61% | 24.07% | 4.63% | 94.44% | 77.78% | 83.33% |
| TouchDesigner | — | — | — | — | — | — |

We measured 9,072 primary intervals and tested 433,566 XY positions across 42 cases. Every coordinate, closure and screen coverage check passed. The 84 original screenshots are included. No vendor or third party has certified these results.

The native TouchDesigner script has been syntax checked only. Our Linux machine lacks a supported [TouchDesigner runtime and GPU](https://derivative.ca/UserGuide/System_Requirements). Dashes represent missing measurements. We assigned no synthetic score and computed no overall ranking.

## Balanced repeat at 600 BN

The repeat uses four fresh blocks in each setting. All four renderers occupy each running-order slot exactly once. Every ordered pair of renderers occurs in adjacent slots once per setting. Each case warms up for 18 updates and measures 72. All 2,304 additional intervals are stored separately. We check the coordinates and coverage after timing and keep the summary per case.

| Setting | Implementation | Hits / 288 | Within 20 ms | Calls/s | Median submission | Mean submission | Hits per block of 72 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Default | Geometry98 va11 editable | 267 | 92.71% | 54.512 | 3.55 ms | 5.017 ms | 69 / 61 / 68 / 69 |
| Default | Geometry98 va11 WebGL | 277 | 96.18% | 55.744 | 0.20 ms | 0.273 ms | 72 / 62 / 72 / 71 |
| Default | Geometry98 va01 rerun | 218 | 75.69% | 44.884 | 8.40 ms | 10.631 ms | 49 / 62 / 57 / 50 |
| Default | Three.js | 284 | 98.61% | 58.774 | 0.30 ms | 0.761 ms | 70 / 71 / 71 / 72 |
| CPU Canvas 2D | Geometry98 va11 editable | 256 | 88.89% | 52.684 | 3.40 ms | 4.473 ms | 47 / 72 / 68 / 69 |
| CPU Canvas 2D | Geometry98 va11 WebGL | 283 | 98.26% | 57.991 | 0.10 ms | 0.509 ms | 70 / 70 / 71 / 72 |
| CPU Canvas 2D | Geometry98 va01 rerun | 255 | 88.54% | 49.373 | 6.60 ms | 8.628 ms | 71 / 62 / 63 / 59 |
| CPU Canvas 2D | Three.js | 286 | 99.31% | 58.578 | 0.30 ms | 0.538 ms | 71 / 72 / 72 / 71 |

## Use Geometry98 va11

1. Open [Geometry98](https://plabsfill.com/engine/geometry98/). **Paint frame** draws a complete supported sweep with actual editable BN elements. Set Steps 1, start 0 and end 599 for BN1 through BN600. The original loop tests the previous point before advancing. BN0 stays in place. The **PaintV..X** control keeps its original 100 ms delay per point.
2. For the benchmark shape at phase zero, set X to `(256+190*Math.sin(2*Math.PI*(o-1)/600))+"px"` and Y to `(256-142*Math.sin(4*Math.PI*(o-1)/600))+"px"`. Use a quoted glyph and constant CSS color. Z can be blank. The original painter handles unsupported expressions and brushes via PaintV..X.
3. Choose **WebGL preview · va11** for the animated figure eight. **Read X/Y/Z** samples your current expressions with a fixed RGB color. This is a separate 512 × 512 point view. It takes Z into the buffer and displays an XY projection without lighting or glyph textures. Each preview step advances the phase by one degree. In expressions, `phase` means radians and `pointCount` is the sweep length. For animation, use X `(256+190*Math.sin(2*Math.PI*(o-1)/pointCount+phase))+"px"` and Y `(256+142*Math.sin(2*phase-4*Math.PI*(o-1)/pointCount))+"px"`. A formula without a changing input can give a still drawing. **Pause**, **Resume** and **Close** affect the preview only.

[The new script](native/render-va11.js) reuses the original BN identities, parses a restricted arithmetic grammar and computes a fresh Float64 coordinate array on each sweep. The editable pass groups style updates before texture work. It retains the CSS readback around half-pixel rounding boundaries. Per-point hooks and unsupported states route through va01. The preview uploads a Float32 buffer per update and draws it using one WebGL 2 draw call. It does not pre-record any phases.

The editor change adds one deferred script tag with a SHA-384 integrity check after the existing va01 tag. If va11 cannot load, va01 remains available. [lab/editor.py](lab/editor.py) accepts only the pinned va01 HTML or the exact additive upgrade. Generate an editor candidate with `python3 lab/editor.py original.htm candidate.htm`. Restoring the previous page or removing the va11 tag reverts the change.

**Full editor regression.** The [offline record](editor-checks.json) covers the editor reload, both painting controls, 600 textured spheres, XYZ, phase aliases, 1:2 synchronization, single-BN editing, preview lifecycle and bounds. It excludes network services. The editor and third-party scripts are separate from the benchmark. Place the original JS dependencies listed in that record in a directory named `assets` and run `python3 lab/test_editor.py index.htm assets checks.json` with the pinned editor page after setting up the environment. The two renderer scripts are bundled locally. [The record checks](record-checks.json) compare 22,200 rounded records plus 600 extra cases near half-pixel boundaries with va01. They also compare the final painter state after each sweep.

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
python3 paired.py paired --check
python3 run.py --smoke --out measurements/smoke
python3 run.py --out measurements/default
python3 run.py --cpu-canvas --out measurements/cpu
python3 paired.py measurements/paired
python3 score.py measurements/default --check
python3 score.py measurements/cpu --check
```

The smoke test checks startup, point data, a pair of screen captures and export at 201 points. It omits full timing trials. The full runs take several minutes. Any new results belong with the machine, browser, settings and date that produced them.

The runner downloads the [pinned GeoGebra Math Apps bundle](https://download.geogebra.org/installers/5.4/geogebra-math-apps-bundle-5-4-940-0.zip), checks its SHA-256 and caches it locally. GeoGebra software is provided separately under [its terms](https://www.geogebra.org/license). The browser fixture uses only loopback resources. Npm provides Chromium, p5.js and Three.js. No vendor installers are included in this folder. Other systems may use a local executable through `CHROMIUM_PATH` or install Playwright Chromium with `python3 -m playwright install chromium` on non-Linux-x64 hosts. Record such runs separately.

## Versions and scope

| Implementation | What ran |
| --- | --- |
| [Geometry98](https://plabsfill.com/engine/geometry98/) | Math-Art build of 27 December 2026. The original RC-01.2 painter, BN properties, cycle helper and va01 are present in all Geometry98 cases. The new cases also load va11. The editable case uses its complete sweep and the preview uses its WebGL point renderer. |
| [FUNEBRA Atari](https://plabsfill.com/bluetooth/theme/LS110600/atari2026va12.htm) | The va12 paint function matches the function in the va23 archive and the [older Atari page](https://plabs.at.ua/bpot/2020/atari.htm). The label refers to this function. |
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
- We separately restored the original delays for one additional 36-point sweep per engine and configuration. Geometry98 requested 100 ms per step and took 3.644 s in the first run. Atari requested 1 ms and took 0.165 s. The harness observed completion on the next animation callback. These deliberate waits are excluded from the main comparison.
- A fresh page and context are used per implementation and size. The four central cases run consecutively in a rotating order, reversed in the second configuration. The observations preserve the order. Three consecutive trials per page each warm up for 18 updates and measure 72 more. Initial loading, geometry setup, screen captures and export occur outside the timed trials. The browser receives one update per requestAnimationFrame callback. Every trial advances 10° per update for two cycles.
- **On-time percentage** = 100 × (number of adjacent animation timestamps at most 20 ms apart) / 216. The threshold is the nominal Geometry98 phase tick, equivalent to a 50 Hz target. Counts measure browser scheduling. Callback timestamps cannot prove that each frame reached the display.
- **Calls per second** = 216,000 / sum of gaps in ms. The CSV column `fps` holds this callback rate. The 95th percentile uses nearest rank. Median submit time measures synchronous update and draw dispatch, excluding deferred GPU work. Hardware, runtime load and rendering conventions vary. Each trial percentage is available to show variability.
- **Memory** is the CDP Runtime.getHeapUsage usedSize difference between the initialized test and the loaded empty harness, after explicit garbage collection at both points. The report uses MiB. JS heap alone cannot establish total memory efficiency.
- **Position accuracy** checks 37 phases including the return to 360°, separately from the timed loop. The largest per-axis error must be ≤ 0.001 logical px. The reads use CSS positions, p5 vectors passed to point(), GeoGebra coordinates the readback of the va11 WebGL buffer or the Three.js position buffer. Closure compares each final position with its initial value. All 42 cases passed both tests.
- **Screen coverage** checks the rendered images at 0° and 50° for a pixel darker than 128/255 within a 3 px radius of each center. A shared pixel can satisfy overlapping points. We also count dark pixels outside all radii. All expected centers had a hit. The archives include the original captures for all sizes and both settings.
- **XYZ interchange** uses a separate 201-point sample with Z = 60 cos(3a). Six measured builds retained all 201 XYZ triplets to 0.001 per axis through the same eight-decimal OBJ point writer and reader. Geometry98 uses its Z field, GeoGebra creates 3D points, p5 uses vectors and Three.js uses its buffer. Atari’s tested path outputs only XY. This checks data fidelity. Native exporter speed, mesh validity and printability are untested.

## Files and audit

[Default](data) and [CPU Canvas](canvas) each contain `frames.csv`, `observations.json`, `scores.json`, `scores.csv`, compressed position arrays, PNGs and OBJ point clouds. Each compressed JSON file has shape [37 phases][N points][2 coordinates]. The `checks` array stores phase number, count within tolerance and worst axis error. Use `python3 verify.py` to verify the report against both raw runs and all captures. The [reference files](reference) are copied directly from the [va01 release](https://github.com/funebra/math-art-engine/tree/21dad73647df375ebbbc7d45892d3fc1f5242763/benchmarks/va01). The unchanged OBJ comment and optional TouchDesigner script retain the va00 protocol names. To refresh the offline snapshot from the same score files, run `python3 lab/snapshot.py`. That script rewrites the snapshot and both CSV tables. The written interpretations in this report describe the December measurements.

## Native TouchDesigner lane

On a supported Windows or macOS GPU host with TouchDesigner, start a new empty project and save it in a writable folder. Put [touchdesigner.py](touchdesigner.py) into a new Text DAT under /project1 and run the DAT once. The script creates a new [Script SOP](https://derivative.ca/UserGuide/Script_SOP) and its callback, then writes a new folder containing the observed build, point readbacks, trial cook durations, XY and closure percentages and an OBJ test. Review the saved JSON before comparing correctness. The script times forced SOP cooks only. Keep those numbers separate from the browser callback table. No network upload occurs.
