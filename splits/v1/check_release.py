"""Check the frozen split without downloading waveforms or episode labels."""
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path


def check(folder):
    expected = {
        "dataset": "PROTECT-90", "dataset_version": "1.0.0", "version": "v1",
        "episodes": 9022, "folds": 5, "id_column": "sample_id",
        "roles": ["train", "val", "test"], "validation_per_fold": 1083,
        "labels_sha256": "c1f35ae428894fea893514986d0e55685b66e96bec2d15299f1c7ba3ec93a402",
        "assignments_sha256": "3823e67ca4727853ffd41c20bbf2d0470d006ae797fbdf4b926c6cf01e6127bc",
    }
    meta = json.loads((folder / "manifest.json").read_bytes())
    if any(meta.get(k) != v for k, v in expected.items()):
        raise ValueError("Unexpected v1 manifest")
    raw = (folder / "assignments.csv").read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != expected["assignments_sha256"]:
        raise ValueError("Unexpected v1 assignment checksum")
    reader = csv.reader(io.StringIO(raw.decode("utf-8")))
    if next(reader) != ["sample_id"] + [f"fold_{i}" for i in range(5)]:
        raise ValueError("Invalid columns")
    rows = list(reader)
    ids = [int(row[0]) for row in rows]
    if len(ids) != 9022 or ids != sorted(set(ids)):
        raise ValueError("Invalid episode IDs")
    if any(len(row) != 6 or row[1:].count("test") != 1 for row in rows):
        raise ValueError("Each episode needs exactly one test assignment")
    stats = (folder / "statistics.csv").read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(stats).hexdigest() != "84867db2e95c70e8edfe65bfe450d27c02a7cb35f965c5499569dbffba591a39":
        raise ValueError("Unexpected v1 statistics checksum")
    for i in range(5):
        n = 1805 if i < 2 else 1804
        if Counter(row[i + 1] for row in rows) != dict(train=9022 - n - 1083, val=1083, test=n):
            raise ValueError(f"Incorrect role counts in fold {i}")


if __name__ == "__main__":
    check(Path(__file__).resolve().parent)
    print("Verified PROTECT-90 v1 assignments, role counts and statistics checksum")
