# PROTECT-90: A Fault Dataset for Power System Protection

Open, EMT-simulated high-voltage fault-waveform dataset for transparent and reproducible power-system protection research.

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.21109169-blue.svg)](https://doi.org/10.5281/zenodo.21109169)
[![Code License: MIT](https://img.shields.io/badge/code-MIT-yellow.svg)](LICENSE)
[![Data License: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
![Python](https://img.shields.io/badge/python-3.11-blue.svg)
[![Paper: ISGT Europe 2026](https://img.shields.io/badge/paper-accepted%20%40%20IEEE%20ISGT%20Europe%202026-success.svg)](#citation)
[![arXiv](https://img.shields.io/badge/arXiv-2606.24298-b31b1b.svg)](https://arxiv.org/abs/2606.24298)

This repository is the **showcase and documentation** for PROTECT-90. It points to two separate,
independently citable artifacts — please don't conflate them:

> 📦 **The dataset** — the waveforms + metadata, published on **Zenodo** under
> **DOI [10.5281/zenodo.21109169](https://doi.org/10.5281/zenodo.21109169)** (v1.0.0; concept DOI
> `10.5281/zenodo.18418329`), licensed **CC BY 4.0**. *This is what you download and use.*
>
> 📄 **The paper** — *"PROTECT-90: A Fault Dataset for Power System Protection,"* which describes and
> motivates the dataset, **accepted at IEEE PES ISGT Europe 2026** (Budapest, Hungary, Oct 19–22 2026;
> IEEE DOI to be assigned). Preprint available now: **[arXiv:2606.24298](https://arxiv.org/abs/2606.24298)**.
> *This is the scholarly reference for the dataset's design.*

See [Citation](#citation) for how to cite each. **PROTECT-90** comprises **9,022 physically consistent electromagnetic-transient (EMT) simulation
episodes** on a standardized **90 kV double-line** topology, with synchronized three-phase voltage and
current waveforms recorded at **eight measurement locations (48 channels)** at **6.4 kHz**. Every episode
is generated under *physically constrained domain randomization* of grid operating points, line
parameters, and fault conditions, and is released with structured, machine-readable metadata. All
modeling assumptions and parameter bounds are explicitly documented for cross-study comparability.

> 👉 **Start with [`explore.ipynb`](explore.ipynb)** — a guided tour that loads the data, explains the
> schema, and reproduces every figure below straight from the release.

---

## At a glance

| Property | Value |
|---|---|
| Episodes | **9,022** fault scenarios (no non-fault class) |
| Per episode | pandas DataFrame **(6,400 samples × 49 columns)**, one `.pkl` file |
| Sampling rate | **6.4 kHz** (128 samples per 50 Hz cycle); 10 µs fixed-step EMT solver |
| Episode duration | **1.0 s** analysis window (after a 0.1 s warm-up) |
| Channels | **48** = 8 relay locations × (3 phase currents + 3 phase voltages), plus 1 `time_s` column |
| Measurements | ideal three-phase V/I signals — no CT/VT instrument-transformer models |
| Topology | **90 kV double-line** — buses 1–2–3, four line sections (`Line_1_2_a/b`, `Line_2_3_a/b`) |
| Fault types | SLG, LL, LLG, LLL (≈ uniformly distributed) |
| Simulator | DIgSILENT PowerFactory (EMT mode) |
| Archive size | ~12.5 GB compressed, ~31 GB uncompressed; metadata CSV ~7.3 MB |
| Missing values | none |
| License | dataset: **CC BY 4.0** · this repo's code: **MIT** |
| DOI | [10.5281/zenodo.21109169](https://doi.org/10.5281/zenodo.21109169) (v1.0.0) · concept: `10.5281/zenodo.18418329` |

---

## Get the data

Download from Zenodo: **https://doi.org/10.5281/zenodo.21109169**

After extracting the preprocessed archive you get this layout:

```
<DATA_DIR>/
├── hv_double_line_90kv_labels.csv                    # per-episode metadata (9,022 rows)
└── hv_double_line_90kv_preprocessed_data/
    └── {sample_id}_sample_hv_double_line_90kv.pkl    # one DataFrame per episode
```

## Quickstart

```python
import pandas as pd

meta = pd.read_csv("hv_double_line_90kv_labels.csv")          # 9,022 episodes
ep   = pd.read_pickle(
    "hv_double_line_90kv_preprocessed_data/0_sample_hv_double_line_90kv.pkl"
)                                                             # (6400, 49)

print(ep.shape)                       # (6400, 49)
print(ep.columns[0])                  # time_s  (0 .. 1.0 s)
print(ep["Bus_2_Line_02_03A_cur_L1_A"].head())   # phase-A current at the Bus-2 relay of Line_2_3_a
```

Run `pip install -r requirements.txt` and open [`explore.ipynb`](explore.ipynb) for the full walkthrough.

---

## Build labelled windows with GridWaveforms

This example makes 10 ms decision windows every 5 ms from PROTECT-90 v1.0.0
episode 0. Put the original ZIP and CSV from the
[Zenodo release](https://doi.org/10.5281/zenodo.21109169) in the same directory.
The ZIP download is about 12 GB. The steps below extract just one episode.
Use the pickle files from the trusted dataset release.

With Git and Python 3.12 installed, create a virtual environment and install
the pinned GridWaveforms release candidate. These commands use a POSIX shell.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install 'gridwaveforms[contract] @ git+https://github.com/julianoelhaf/GridWaveforms.git@b47050c6e74b8ece858a821770b7f637ab5e3b62'
```

Set `DATA_DIR` to the download directory and choose a new workspace.

```sh
export DATA_DIR="/absolute/path/to/PROTECT-90-downloads"
export WORK="$PWD/protect90-episode0"

python - <<'PY'
import os
from pathlib import Path, PurePosixPath
from shutil import copyfile, copyfileobj
from zipfile import ZipFile

data = Path(os.environ["DATA_DIR"])
work = Path(os.environ["WORK"])
episode = "0_sample_hv_double_line_90kv.pkl"
label_csv = "hv_double_line_90kv_labels.csv"

with ZipFile(data / "hv_double_line_90kv_preprocessed_data.zip") as archive:
    entries = [item for item in archive.infolist()
               if not item.is_dir() and PurePosixPath(item.filename).name == episode]
    if len(entries) != 1:
        raise ValueError(f"Expected one archive entry for {episode}, found {len(entries)}")
    work.mkdir()
    episodes = work / "input" / "preprocessed_data"
    episodes.mkdir(parents=True)
    with archive.open(entries[0]) as source, (episodes / episode).open("wb") as target:
        copyfileobj(source, target)

copyfile(data / label_csv, work / "input" / label_csv)
PY
```

The staged input has this layout.

```text
protect90-episode0/
└── input/
    ├── hv_double_line_90kv_labels.csv
    └── preprocessed_data/
        └── 0_sample_hv_double_line_90kv.pkl
```

Build into a separate directory. GridWaveforms matches the staged recording
to its event annotation by `sample_id` and writes the waveform array, Parquet
labels, metadata, and manifest under `build/windows/PROTECT-90/`.

```sh
mkdir "$WORK/build"
python -m gridwaveforms.create_windows dataset=protect90 \
  "paths.benchmark_root=$WORK/build" \
  "dataset.tmp_data_directory=$WORK/input" \
  window_extraction.window_length=0.010 \
  window_extraction.step_length_seconds=0.005
```

Open the exact partition and inspect the first window labelled `fault_start`.
The waveform and label use the same row position.

```sh
python - <<'PY'
import os
from pathlib import Path

from gridwaveforms import open_windows

raw = (Path(os.environ["WORK"]) / "build" / "windows" / "PROTECT-90"
       / "X_hv_double_line_90kv_W0p010_S0p005.raw")
windows = open_windows(raw)
relay = windows.relay("Bus_2_Line_02_03A", order="current-first")
position = next(i for i, status in enumerate(windows.labels["status"])
                if status == "fault_start")
currents = relay.x[position][:, :3]
label = windows.labels.iloc[position]

print(currents.shape)  # (64, 3)
print([(channel["phase"], channel["unit"]) for channel in relay.channels[:3]])
# [('L1', 'A'), ('L2', 'A'), ('L3', 'A')]
print(label[["sample_id", "window_idx", "status"]].to_dict())
# {'sample_id': 0, 'window_idx': 15, 'status': 'fault_start'}
PY
```

Episode 0 produces 31 windows across 48 channels. A 10 ms window at 6.4 kHz
contains 64 samples per channel. When evaluating a
model, keep all overlapping windows and all relay views from one episode in
the same fold. The example uses one window geometry. For paper-specific
geometries, channels, and splits, refer to the
[IJEPES evaluation framework](https://github.com/julianoelhaf/protection-eval-framework)
and the [deep-learning companion](https://github.com/julianoelhaf/dl-fault-analysis).

---

## Schema

### Episode DataFrame — `(6400, 49)`

| Column(s) | Description |
|---|---|
| `time_s` | time axis, 0 → 1.0 s in steps of 1/6400 s |
| 48 channel columns | instantaneous three-phase currents [A] and voltages [V] |

The episode tensor can be read as `X ∈ ℝ^(8 × 6 × 6400)` — 8 relay locations × 6 channels (Iabc + Vabc)
× 6,400 time steps. Channel names are self-describing:

```
Bus_{bus}_Line_{from:02d}_{to:02d}{A|B}_{cur|vol}_L{phase}_{A|V}
```

e.g. `Bus_2_Line_02_03A_vol_L3_V` = phase-L3 voltage at the **Bus-2** relay of line section
**`Line_2_3_a`**. The 8 measurement locations are the sending (S, lower-numbered bus) and receiving
(R, higher-numbered bus) relays of the four line sections.

### Metadata CSV — key columns

| Column | Meaning |
|---|---|
| `sample_id` | episode id (matches the `.pkl` filename) |
| `sc_type` | fault category: **0 = LLL**, **1 = LL**, **2 = SLG**, **3 = LLG** |
| `phase_select` | involved-phase selector (base-phase rotation A/B/C) |
| `fault_target` | faulted line section (`Line_1_2_a/b`, `Line_2_3_a/b`) |
| `sc_location` | fault position, % of line length from the sending bus |
| `fault_resistance` | fault resistance [Ω] |
| `t_evnt_start`, `t_evnt_end` | fault inception / clearing time [s] |
| `line_*_{length,xline,rline,cline,xline0,rline0,cline0}` | per-line parameters (length km; R/X Ω/km; C µF/km; `*0` = zero-sequence) |
| `*_on`, `ext_grid_*`, `load_*` | topology switching states, external-grid strength, load set-points |

Suggested task targets: `sc_type`/`phase_select` (fault classification), `fault_target` (fault-line
identification), `sc_location` (fault localization).

### Optional episode-level reference split

[Reference split v1](splits/v1/README.md) fixes five train/validation/test
partitions for all four tasks and all window lengths. Join by `sample_id` before
filtering task-specific windows. This companion file is separate from the
original Zenodo release. To reproduce a previous study, use its archived folds.

---

## Domain randomization

Every episode independently samples the following parameters within explicitly documented, physically
plausible bounds (all combinations must satisfy load-flow convergence and EMT stability; line R/X is
constrained to [0.05, 0.5]):

| Parameter | Unit | Min | Max |
|---|---|---|---|
| Fault resistance `R_f` | Ω | 0.1 | 10 |
| Fault inception `t_f` | s | 0.2 | 0.5 |
| Line length `ℓ` | km | 10 | 60 |
| Series resistance `R′` | Ω/km | 0.01 | 0.20 |
| Series reactance `X′` | Ω/km | 0.35 | 0.45 |
| Shunt capacitance `C′` | nF/km | 8.5 | 10 |
| Load active power `P` | MW | 20 | 50 |
| Load reactive power `Q` | Mvar | −20 | 20 |
| Short-circuit power `S_k″` | MVA | 90 | 1000 |
| Voltage magnitude `V` | pu | 0.95 | 1.05 |
| Voltage angle `φ` | deg | −180 | 180 |

The secondary corridors (`Line_1_2_b`, `Line_2_3_b`) and the external grid at Bus 3 are switched out in
~50 % of scenarios, covering both single- and double-circuit configurations and reduced-infeed conditions.

---

## What the dataset looks like

Example fault episodes (one per category), at the sending relay of the faulted line — fault inception
and clearing are dashed:

![Example fault waveforms](figures/example_waveforms.png)

Fault categories are close to balanced; the faulted line section is not (the `_b` corridors are
switched out of service in ~50 % of scenarios):

![Class balance](figures/class_balance.png)

Fault location, resistance, and inception time are each sampled roughly uniformly across their ranges:

![Domain-randomisation coverage](figures/scenario_coverage.png)

All three figures are regenerated from the release by [`explore.ipynb`](explore.ipynb).

---

## Citation

The dataset and the paper are **two distinct artifacts** — cite the one(s) you actually rely on
(both, if you use the data *and* refer to its design). See also [`CITATION.cff`](CITATION.cff).

**1. The dataset** (Zenodo) — cite this if you use the waveforms/metadata:

```bibtex
@dataset{kordowich2026protect90,
  author    = {Kordowich, Georg and Oelhaf, Julian and Bergler, Christian and
               Maier, Andreas and J{\"a}ger, Johann and Bayer, Siming},
  title     = {{PROTECT-90: A Fault Dataset for Power System Protection}},
  year      = {2026},
  publisher = {Zenodo},
  version   = {1.0.0},
  doi       = {10.5281/zenodo.21109169},
  url       = {https://doi.org/10.5281/zenodo.21109169},
  note      = {Concept DOI (all versions): 10.5281/zenodo.18418329}
}
```

**2. The paper** (IEEE PES ISGT Europe 2026) — cite this when referring to the dataset's design and
rationale. It has been **accepted**; final page numbers and DOI will be added once the proceedings
are published:

```bibtex
@inproceedings{oelhaf2026protect90,
  author        = {Oelhaf, Julian and Kordowich, Georg and Bergler, Christian and
                   Maier, Andreas and J{\"a}ger, Johann and Bayer, Siming},
  title         = {{PROTECT-90: A Fault Dataset for Power System Protection}},
  booktitle     = {2026 IEEE PES Innovative Smart Grid Technologies Europe (ISGT EUROPE)},
  address       = {Budapest, Hungary},
  year          = {2026},
  eprint        = {2606.24298},
  archivePrefix = {arXiv},
  note          = {Accepted; final pages and IEEE DOI to appear}
}
```

Preprint: [arXiv:2606.24298](https://arxiv.org/abs/2606.24298).

---

## Acknowledgments

The PROTECT-90 dataset was **created and generated by Georg Kordowich** (Institute of Electrical
Energy Systems, FAU), who designed and ran the DIgSILENT PowerFactory EMT simulation and
domain-randomization pipeline that produced all 9,022 episodes.

Funded by the Deutsche Forschungsgemeinschaft (DFG, German Research Foundation) — 535389056.

---

## Contact

Julian Oelhaf — [julian.oelhaf@fau.de](mailto:julian.oelhaf@fau.de) ·
Georg Kordowich — [georg.kordowich@fau.de](mailto:georg.kordowich@fau.de) ·
[github.com/julianoelhaf](https://github.com/julianoelhaf)

Friedrich-Alexander-Universität Erlangen-Nürnberg (FAU) — Pattern Recognition Lab (PRL) ·
Institute of Electrical Energy Systems (EES) · Ostbayerische Technische Hochschule Amberg-Weiden (OTH AW)

---

## License

Two separate works, two licenses:

- **This repository** (code, notebook, figures, documentation) — **MIT**. See [LICENSE](LICENSE).
- **The PROTECT-90 dataset** (waveforms + metadata on Zenodo) — **CC BY 4.0**:
  <https://creativecommons.org/licenses/by/4.0/>.

This split follows the DFG *Guidelines for Safeguarding Good Research Practice* (Guideline 13):
self-developed research software is released under an appropriate software licence and documented in a
persistent, citable manner (see [`CITATION.cff`](CITATION.cff)), while the research data carries a
suitable open-content licence.
