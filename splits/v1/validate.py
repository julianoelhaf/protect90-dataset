"""Audit the local release and print reproducible split statistics (CSV)."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

import numpy as np
import pandas as pd


def audit(labels, root):
    meta = json.loads((root / "manifest.json").read_bytes())
    raw = (root / "assignments.csv").read_bytes().replace(b"\r\n", b"\n")
    for data, key in [(labels.read_bytes(), "labels"), (raw, "assignments")]:
        if hashlib.sha256(data).hexdigest() != meta[key + "_sha256"]:
            raise ValueError(f"{key} checksum mismatch")
    episodes = pd.read_csv(labels, index_col="sample_id").sort_index()
    roles = pd.read_csv(io.BytesIO(raw), index_col="sample_id")
    if len(roles) != 9022 or not roles.index.equals(episodes.index) or not roles.index.is_unique:
        raise ValueError("Episode identity mismatch")
    if not (roles.eq("test").sum(axis=1) == 1).all():
        raise ValueError("Test folds must partition the episodes")
    phase = episodes.phase_select.where(episodes.sc_type != 0, 0)
    kind = episodes.sc_type * 3 + phase
    line = episodes.fault_target
    pos = episodes.sc_location
    bins = (pos // 10).clip(upper=9).astype(int)
    joint = pd.MultiIndex.from_arrays([kind, line, bins])
    coarse = pd.MultiIndex.from_arrays([kind, line, bins // 2])
    if joint.nunique() != 400 or coarse.nunique() != 200:
        raise ValueError("Unexpected stratum counts")
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["fold", "role", "episodes", "fault_types", "lines", "strata_20pct",
                     "min_per_20pct_stratum", "strata_10pct", "mean_location_pct"])
    test_counts = []
    for fold in range(5):
        n = 1805 if fold < 2 else 1804
        for role, size in (("train", 9022 - n - 1083), ("val", 1083), ("test", n)):
            mask = roles[f"fold_{fold}"].eq(role)
            counts = coarse[mask].value_counts()
            if mask.sum() != size or len(counts) != 200:
                raise ValueError(f"Size or coverage mismatch in {fold} {role}")
            if role == "test":
                test_counts.append(joint[mask].value_counts())
            writer.writerow([fold, role, size, kind[mask].nunique(), line[mask].nunique(),
                             len(counts), counts.min(), joint[mask].nunique(),
                             f"{pos[mask].mean():.8f}"])
    matrix = pd.concat(test_counts, axis=1).fillna(0).to_numpy()
    if np.ptp(matrix, axis=1).max() > 1 or np.count_nonzero(matrix) != 1999:
        raise ValueError("Fine stratum allocation mismatch")
    return out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("labels", type=Path)
    folder = Path(__file__).resolve().parent
    result = audit(parser.parse_args().labels, folder)
    if result != (folder / "statistics.csv").read_text(encoding="utf-8"):
        raise ValueError("Statistics mismatch")
    print(result, end="")
