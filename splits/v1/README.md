# PROTECT-90 reference split v1

This optional five-fold protocol assigns all windows of a simulated episode to
the same role. Use it for new comparisons across FD, FC, FLI and FL at 10, 20,
30, 40 and 50 ms. For historical results retain the original study splits.
A common split does not change window eligibility, task targets or preprocessing.

[assignments.csv](assignments.csv) is authoritative. Each of the 9,022 rows
contains the original integer `sample_id` and roles for `fold_0` to `fold_4`.
IDs have gaps. Never use row offsets as IDs. With a window label table `labels`
and the repository root as the working directory:

```python
import pandas as pd

roles = pd.read_csv("splits/v1/assignments.csv").set_index("sample_id", verify_integrity=True)
role = labels["sample_id"].map(roles["fold_0"])
if role.isna().any():
    raise ValueError("Missing or unknown episode ID")
train = labels.loc[role == "train"]
val = labels.loc[role == "val"]
test = labels.loc[role == "test"]
```

Fit data-dependent transforms on training rows only. Use validation for model
selection. Each episode is tested exactly once. Validation sets may overlap
across folds. Record the dataset release, split version, fold, task population
and window configuration with each result.

## Construction

Sort episodes by increasing sample ID. The joint stratum consists of fault type,
faulted line and fault position in ten equal intervals of line length. Intervals
include their left endpoint and the last includes 100%. For phase selectors
0, 1, 2 the types by sc_type are 0 (ABC, ABC, ABC), 1 (AB, BC, AC),
2 (AG, BG, CG) and 3 (ABG, BCG, ACG). See [manifest.json](manifest.json)
for the sort order, software version and SHA-256 checksums.

1. Use one NumPy PCG64 stream seeded with 42. Permute the sorted episodes and
   stably sort the permutation by joint stratum.
2. Assign zero-based rank modulo five to the test fold across the entire list.
3. For each fold in ascending order, take the remaining episodes in ID order,
   permute and stably sort by stratum again. For pool size N draw a uniform
   integer u in [0, N). Assign row i to validation when the integer quotient
   of (1083 i + u) divided by N increases from i to i+1. Use the rest for training.

| Folds | Train | Validation | Test |
|---|---:|---:|---:|
| 0, 1 | 6,134 | 1,083 | 1,805 |
| 2, 3, 4 | 6,135 | 1,083 | 1,804 |

Across test folds, counts per stratum differ by at most one. One stratum
contains only four episodes and is absent from fold 4's test set. At 20%
resolution all 200 strata occur in every role of every fold. See
[statistics.csv](statistics.csv) for coverage at both resolutions.

## Verification

Run `python splits/v1/check_release.py` from the repository root with Python
3.12. This offline check verifies the frozen checksums, episode IDs and fold
sizes using only the standard library. The same check runs in CI. To recompute
the coverage statistics from the original metadata, use the full audit below.


Run `python splits/v1/validate.py path/to/original_metadata.csv` with NumPy and
pandas. Use the original metadata bytes from the dataset release. Assignment
checksums use LF line endings. The single-episode example in the main README uses an earlier GridWaveforms
revision for extraction. For the split API, install the 0.3.0rc8 candidate
from its source tree with `python -m pip install ".[contract]"` in a separate
environment. The following
also checks the packaged copy and regenerates the entire assignment:

```python
from gridwaveforms.splits import load_reference_split

args = ("PROTECT-90", "v1", 0)
external = load_reference_split(*args, directory="splits/v1",
                                labels_path="path/to/original_metadata.csv")
assert external == load_reference_split(*args)
```

Keep v1 immutable. A changed assignment requires a new version, checksum,
statistics and corresponding GridWaveforms resource.

Derived from Kordowich et al., [PROTECT-90 v1.0.0](https://doi.org/10.5281/zenodo.21109169)
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). The episode roles
and summary statistics are additions to the original metadata.
