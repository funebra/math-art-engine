# FUNEBRA™ Engine Benchmark va00

pLabs Entertainment · 27 December 2026  
[Interactive report](https://funebra.github.io/math-art-engine/benchmarks/va00/) · [All scores in CSV](FUNEBRA-va00-results.csv) · [Raw timings](data/frames.csv) · [CPU Canvas timings](canvas/frames.csv)

We measured **6,480 animation callback intervals** in 30 browser cases. Three.js reached the 20 ms target most consistently in this environment. All five implementations passed every one of the 309,690 coordinate checks. The browser percentages describe one workload on one machine. This is a first-party test with open code and data.

## Percentage of intervals within 20 ms

Each cell represents 216 intervals. The first three columns use Chromium’s default Canvas 2D setting. The last three repeat the same work with accelerated Canvas 2D disabled. Both runs use SwiftShader software WebGL. The two configurations ran sequentially, so machine load may explain some of the difference.

| Implementation | Default 36 | Default 201 | Default 600 | CPU 36 | CPU 201 | CPU 600 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Geometry98 | 98.15% | 55.09% | 0.46% | 98.61% | 72.22% | 0.46% |
| FUNEBRA Atari | 97.22% | 59.72% | 3.24% | 98.61% | 90.74% | 13.89% |
| p5.js | 74.07% | 16.67% | 5.56% | 89.81% | 95.37% | 97.69% |
| GeoGebra Classic | 42.59% | 34.26% | 11.57% | 98.15% | 98.15% | 83.80% |
| Three.js | 99.07% | 98.61% | 100.00% | 98.61% | 98.15% | 98.15% |
| TouchDesigner | — | — | — | — | — | — |

At 600 points Geometry98 still produced the right coordinates at about 19 callbacks/s. Only one interval out of 216 met the more demanding 20 ms target in each configuration. At 201 points Atari used the least additional retained JavaScript heap, about 0.29 MiB, and Geometry98 used about 0.34 MiB. These figures exclude much of the cost of native objects, DOM storage, graphics buffers and process memory.

The native TouchDesigner script has been syntax checked only. Our Linux machine lacks a supported [TouchDesigner runtime and GPU](https://derivative.ca/UserGuide/System_Requirements). Dashes represent missing measurements. We assigned no synthetic score and computed no overall ranking.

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
| [Geometry98](https://plabsfill.com/engine/geometry98/) | Math-Art build of 27 December 2026. The installed RC-01.2 paint function, BN properties and cycle helper ran against a minimal browser DOM. |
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
- Both FUNEBRA painters run the original `mvx()` once per point and once more to reset, using a fresh index for each sweep. Each original delay request goes into a synchronous queue, so one sweep becomes one animation update. Full editors, optional sphere textures, storage, network services and independent clocks stay outside this controlled workload. All engines receive the same input phase. The test measures phase response and closure. It leaves independent clock drift untested.
- We separately restored the original delays for one additional 36-point sweep per engine and configuration. Geometry98 requested 100 ms per step and took 3.666 s in the first run. Atari requested 1 ms and took 0.149 s. The harness observed completion on the next animation callback. These deliberate waits are excluded from the main comparison.
- A fresh page and context are used per implementation and size. The order rotates by two at each size and is retained in the data. Three consecutive trials per page each warm up for 18 updates and measure 72 more. Initial loading, geometry setup, screen captures and export occur outside the timed trials. The browser receives one update per requestAnimationFrame callback. Every trial advances 10° per update for two cycles.
- **On-time percentage** = 100 × (number of adjacent animation timestamps at most 20 ms apart) / 216. The threshold is the nominal Geometry98 phase tick, equivalent to a 50 Hz target. Counts measure browser scheduling. Callback timestamps cannot prove that each frame reached the display.
- **Calls per second** = 216,000 / sum of gaps in ms. The CSV column `fps` holds this callback rate. The 95th percentile uses nearest rank. Median submit time measures synchronous update and draw dispatch, excluding deferred GPU work. Hardware, runtime load and rendering conventions vary. Each trial percentage is available to show variability.
- **Memory** is the CDP Runtime.getHeapUsage usedSize difference between the initialized test and the loaded empty harness, after explicit garbage collection at both points. The report uses MiB. JS heap alone cannot establish total memory efficiency.
- **Position accuracy** checks 37 phases including the return to 360°, separately from the timed loop. The largest per-axis error must be ≤ 0.001 logical px. The reads use CSS positions, p5 vectors passed to point(), GeoGebra coordinates or the Three.js position buffer. Closure compares each final position with its initial value. All 30 cases passed both tests.
- **Screen coverage** checks the rendered images at 0° and 50° for a pixel darker than 128/255 within a 3 px radius of each center. A shared pixel can satisfy overlapping points. We also count dark pixels outside all radii. All expected centers had a hit. The archives include the original captures at 201 points for both settings.
- **XYZ interchange** uses a separate 201-point sample with Z = 60 cos(3a). Four adapters retained all 201 XYZ triplets to 0.001 per axis through the same eight-decimal OBJ point writer and reader. Geometry98 uses its Z field, GeoGebra creates 3D points, p5 uses vectors and Three.js uses its buffer. Atari’s tested path outputs only XY. This checks data fidelity. Native exporter speed, mesh validity and printability are untested.

## Files and audit

[Default](data) and [CPU Canvas](canvas) each contain `frames.csv`, `observations.json`, `scores.json`, `scores.csv`, compressed position arrays, PNGs and OBJ point clouds. Each compressed JSON file has shape [37 phases][N points][2 coordinates]. The `checks` array stores phase number, count within tolerance and worst axis error. Use `python3 verify.py` to verify the report against both raw runs and the archived 201-point captures. To refresh the offline snapshot from the same score files, run `python3 lab/snapshot.py`. That script rewrites the snapshot and combined CSV. The written interpretations in this report describe the December measurements.

## Native TouchDesigner lane

On a supported Windows or macOS GPU host with TouchDesigner, start a new empty project and save it in a writable folder. Put [touchdesigner.py](touchdesigner.py) into a new Text DAT under /project1 and run the DAT once. The script creates a new [Script SOP](https://derivative.ca/UserGuide/Script_SOP) and its callback, then writes a new folder containing the observed build, point readbacks, trial cook durations, XY and closure percentages and an OBJ test. Review the saved JSON before comparing correctness. The script times forced SOP cooks only. Keep those numbers separate from the browser callback table. No network upload occurs.
