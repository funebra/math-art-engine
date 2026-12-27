# FUNEBRA™ Engine Benchmark va01

pLabs Entertainment · 27 December 2026  
[Interactive report](https://funebra.github.io/math-art-engine/benchmarks/va01/) · [Changes from va00](FUNEBRA-va01-vs-va00.csv) · [Scores](FUNEBRA-va01-results.csv) · [Published va00](https://funebra.github.io/math-art-engine/benchmarks/va00/) · [Open Geometry98](https://plabsfill.com/engine/geometry98/)

## Geometry98 with 600 BN

The new **Paint frame** control painted all 600 points with the same screen coordinates as va00. With the default Canvas setting the median time to submit the sweep fell from **38.55 ms to 5.90 ms**. The browser delivered 209 of 216 callbacks within 20 ms, up from 1 of 216 in the published va00 run.

The table compares va01 with the original published observations and with a fresh run of the same original painter in this experiment. Each entry describes one Canvas configuration. A positive change in the on-time share is measured in percentage points. The rate gain is 100 × (new rate / old rate − 1). The reduction in submission time is 100 × (1 − new time / old time). Calculations use unrounded timings.

| Canvas | va00 reference | On time, va00 → va01 | Change | Callbacks/s, va00 → va01 | Rate gain | Median update, va00 → va01 | Time saved |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | Published | 0.46% → 96.76% | +96.30 pp | 19.460 → 56.105 | +188.31% | 38.55 → 5.90 ms | 84.70% |
| Default | Rerun | 1.39% → 96.76% | +95.37 pp | 18.893 → 56.105 | +196.96% | 37.20 → 5.90 ms | 84.14% |
| CPU | Published | 0.46% → 76.85% | +76.39 pp | 19.116 → 42.631 | +123.02% | 37.25 → 7.75 ms | 79.19% |
| CPU | Rerun | 0.00% → 76.85% | +76.85 pp | 15.981 → 42.631 | +166.77% | 48.05 → 7.75 ms | 83.87% |

**Accuracy.** All 44,400 sampled 600-point positions passed the independent 0.001 px tolerance across both settings. The largest error was 0.0004998931 px. The 37-phase position arrays were byte-identical to both va00 references. The 600-point screenshots at 0° and 50° matched the fresh baseline pixel for pixel in each configuration. At 201 points the shared OBJ files also matched byte for byte. These observations establish agreement for the sampled workload. They cannot prove an exact real-number identity for arbitrary constructions.

**Scope.** These first-party measurements cover one isolated browser scene on one machine. Timing the painter excludes full editor layout, sphere textures, storage, network services and printing. At 201 points with default Canvas the update took 3.45 ms versus 12.25 ms for the fresh baseline, while the on-time share fell from 93.98% to 84.26%. Timing varied across trials. Use the complete tables and run on your own hardware when choosing a renderer.

## Percentage of intervals within 20 ms

Each cell represents three trials of 72 intervals. The two Geometry98 rows use results measured together in va01. The first three columns use Chromium’s default Canvas 2D setting. The last three repeat the work with accelerated Canvas 2D disabled. Both runs use SwiftShader software WebGL.

| Implementation | Default 36 | Default 201 | Default 600 | CPU 36 | CPU 201 | CPU 600 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Geometry98 va01 | 97.22% | 84.26% | 96.76% | 99.07% | 99.54% | 76.85% |
| Geometry98 va00 rerun | 93.06% | 93.98% | 1.39% | 93.06% | 88.89% | 0.00% |
| FUNEBRA Atari | 93.06% | 85.19% | 11.57% | 97.69% | 87.96% | 4.63% |
| p5.js | 76.85% | 27.78% | 17.13% | 94.44% | 97.69% | 97.69% |
| GeoGebra Classic | 57.41% | 32.41% | 0.46% | 96.30% | 85.19% | 82.41% |
| Three.js | 99.07% | 98.61% | 99.54% | 98.61% | 97.22% | 97.69% |
| TouchDesigner | — | — | — | — | — | — |

We measured 7,776 intervals and tested 371,628 XY positions across 36 cases. All positions, closures and screen coverage checks passed. Each of the 72 original screenshots is included. This is a pLabs test with published code and raw observations. No vendor or third party has certified the results.

The native TouchDesigner script has been syntax checked only. Our Linux machine lacks a supported [TouchDesigner runtime and GPU](https://derivative.ca/UserGuide/System_Requirements). Dashes represent missing measurements. We assigned no synthetic score and computed no overall ranking.

## Use Geometry98 va01

1. Open [Geometry98](https://plabsfill.com/engine/geometry98/). For a 600-BN construction choose Steps 1, start 0 and end 599. The legacy loop tests the previous point, then advances. The sweep writes BN1 through BN600 and leaves BN0 untouched.
2. Use **Paint frame** for a complete compatible sweep. For the benchmark shape at phase zero, set X to `(256+190*Math.sin(2*Math.PI*(o-1)/600))+"px"` and Y to `(256-142*Math.sin(4*Math.PI*(o-1)/600))+"px"`. Use a quoted glyph and constant CSS color. Z can be blank.
3. **PaintV..X** keeps the original progressive cadence. It supports the existing custom scripts, dynamic text and image brushes. The complete-frame control declines unsupported input, missing nodes, oversized sweeps or an active painter.

The [va01 script](native/render-va01.js) parses common arithmetic, trigonometry and polygon formulas once per input change. It reuses unchanged text and color, keeps the original BN order, reads back serialized positions and retains the original recording and phase steps. Repeated compatible sphere sweeps can reuse matching textures. The complete sweep updates the counter once. The existing per-point mode keeps its requested 100 ms delay and falls back to the installed RC-01.2 painter for expressions outside this subset.

The additive editor change is one deferred script tag with a SHA-384 integrity check. The original painter stays available if the script cannot load. [lab/editor.py](lab/editor.py) accepts only the pinned December 27 source or that exact upgrade. To create a candidate use `python3 lab/editor.py original.htm candidate.htm`. Rollback removes that exact tag or restores the verified backup.

**Full editor regression.** The [separate integration check](editor-checks.json) runs the pinned HTML and its dependencies in a disposable browser with public requests disabled. It tests a reload, both controls, 600 spheres, XYZ, phase aliases, 1:2 synchronization, single-point editing of BN103, the fallback and overrun protection. Live services are outside the fixture. The editor and third-party scripts are separate from this benchmark. To repeat the editor test, put the original JS files listed in the JSON in a directory named `assets` and run `python3 lab/test_editor.py index.htm assets checks.json` with the pinned editor page after setting up the environment below.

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
python3 run.py --smoke --out measurements/smoke
python3 run.py --out measurements/default
python3 run.py --cpu-canvas --out measurements/cpu
python3 score.py measurements/default --check
python3 score.py measurements/cpu --check
```

The smoke test checks startup, point data, a pair of screen captures and export at 201 points. It omits full timing trials. The full runs take several minutes. Any new results belong with the machine, browser, settings and date that produced them.

The runner downloads the [pinned GeoGebra Math Apps bundle](https://download.geogebra.org/installers/5.4/geogebra-math-apps-bundle-5-4-940-0.zip), checks its SHA-256 and caches it locally. GeoGebra software is provided separately under [its terms](https://www.geogebra.org/license). The browser fixture uses only loopback resources. Npm provides Chromium, p5.js and Three.js. No vendor installers are included in this folder. Other systems may use a local executable through `CHROMIUM_PATH` or install Playwright Chromium with `python3 -m playwright install chromium` on non-Linux-x64 hosts. Record such runs separately.

## Versions and scope

| Implementation | What ran |
| --- | --- |
| [Geometry98](https://plabsfill.com/engine/geometry98/) | Math-Art build of 27 December 2026. The original RC-01.2 painter, BN properties and cycle helper ran against a minimal browser DOM. The second version also loaded the same va01 script used in the editor. |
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
- The va00 rerun and Atari call the original `mvx()` once per point and once more to reset. Their requested waits are drained immediately, as in va00. Geometry98 va01 directly calls `G98RenderVA01.paintFrame()`. Both paths evaluate the same input expressions, record every point, and start each sweep with a fresh index. One sweep becomes one animation update. Full editors, optional sphere textures, storage, network services and independent clocks stay outside this controlled workload. All engines receive the same input phase. The test measures phase response and closure. It leaves independent clock drift untested.
- We separately restored the original delays for one additional 36-point sweep per engine and configuration. Geometry98 requested 100 ms per step and took 3.664 s in the first run. Atari requested 1 ms and took 0.208 s. The harness observed completion on the next animation callback. These deliberate waits are excluded from the main comparison.
- A fresh page and context are used per implementation and size. The order rotates by two at each size. The two Geometry98 builds run next to each other, alternating which runs first across sizes and settings. The observations preserve the order. Three consecutive trials per page each warm up for 18 updates and measure 72 more. Initial loading, geometry setup, screen captures and export occur outside the timed trials. The browser receives one update per requestAnimationFrame callback. Every trial advances 10° per update for two cycles.
- **On-time percentage** = 100 × (number of adjacent animation timestamps at most 20 ms apart) / 216. The threshold is the nominal Geometry98 phase tick, equivalent to a 50 Hz target. Counts measure browser scheduling. Callback timestamps cannot prove that each frame reached the display.
- **Calls per second** = 216,000 / sum of gaps in ms. The CSV column `fps` holds this callback rate. The 95th percentile uses nearest rank. Median submit time measures synchronous update and draw dispatch, excluding deferred GPU work. Hardware, runtime load and rendering conventions vary. Each trial percentage is available to show variability.
- **Memory** is the CDP Runtime.getHeapUsage usedSize difference between the initialized test and the loaded empty harness, after explicit garbage collection at both points. The report uses MiB. JS heap alone cannot establish total memory efficiency.
- **Position accuracy** checks 37 phases including the return to 360°, separately from the timed loop. The largest per-axis error must be ≤ 0.001 logical px. The reads use CSS positions, p5 vectors passed to point(), GeoGebra coordinates or the Three.js position buffer. Closure compares each final position with its initial value. All 36 cases passed both tests.
- **Screen coverage** checks the rendered images at 0° and 50° for a pixel darker than 128/255 within a 3 px radius of each center. A shared pixel can satisfy overlapping points. We also count dark pixels outside all radii. All expected centers had a hit. The archives include the original captures for all sizes and both settings.
- **XYZ interchange** uses a separate 201-point sample with Z = 60 cos(3a). Five measured builds retained all 201 XYZ triplets to 0.001 per axis through the same eight-decimal OBJ point writer and reader. Geometry98 uses its Z field, GeoGebra creates 3D points, p5 uses vectors and Three.js uses its buffer. Atari’s tested path outputs only XY. This checks data fidelity. Native exporter speed, mesh validity and printability are untested.

## Files and audit

[Default](data) and [CPU Canvas](canvas) each contain `frames.csv`, `observations.json`, `scores.json`, `scores.csv`, compressed position arrays, PNGs and OBJ point clouds. Each compressed JSON file has shape [37 phases][N points][2 coordinates]. The `checks` array stores phase number, count within tolerance and worst axis error. Use `python3 verify.py` to verify the report against both raw runs and all captures. The [reference files](reference) are copied directly from the [va00 release](https://github.com/funebra/math-art-engine/tree/27d5f037e8146afeb81faf51553c8f0cd3edad68/benchmarks/va00). The unchanged OBJ comment and optional TouchDesigner script retain the va00 protocol names. To refresh the offline snapshot from the same score files, run `python3 lab/snapshot.py`. That script rewrites the snapshot and both CSV tables. The written interpretations in this report describe the December measurements.

## Native TouchDesigner lane

On a supported Windows or macOS GPU host with TouchDesigner, start a new empty project and save it in a writable folder. Put [touchdesigner.py](touchdesigner.py) into a new Text DAT under /project1 and run the DAT once. The script creates a new [Script SOP](https://derivative.ca/UserGuide/Script_SOP) and its callback, then writes a new folder containing the observed build, point readbacks, trial cook durations, XY and closure percentages and an OBJ test. Review the saved JSON before comparing correctness. The script times forced SOP cooks only. Keep those numbers separate from the browser callback table. No network upload occurs.
