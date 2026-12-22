import csv
from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "resume_job_pairs.csv"

REQUIRED_COLUMNS = {
    "pair_id",
    "job_id",
    "role_id",
    "job_description",
    "resume_text",
    "label",
    "split"
}


def load_dataset(path=DATA_PATH):
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {path}"
        )

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        if not REQUIRED_COLUMNS.issubset(reader.fieldnames or []):
            raise ValueError("Dataset is missing required columns")

        rows = list(reader)

    if not rows:
        raise ValueError("Dataset is empty")

    for row in rows:
        row["label"] = int(row["label"])

        if row["label"] not in (0, 1, 2):
            raise ValueError("Invalid label")

        if row["split"] not in ("train", "validation", "test"):
            raise ValueError("Invalid split")

        if not row["resume_text"].strip():
            raise ValueError("Empty resume text")

        if not row["job_description"].strip():
            raise ValueError("Empty job description")

    return rows


def split_dataset(rows):
    splits = {
        "train": [],
        "validation": [],
        "test": []
    }

    for row in rows:
        splits[row["split"]].append(row)

    for name, records in splits.items():
        if not records:
            raise ValueError(f"Empty split: {name}")

    return splits


def check_leakage(splits):
    for field in (
        "pair_id",
        "job_id",
        "role_id",
        "resume_text",
        "job_description"
    ):
        seen = {}

        for split, rows in splits.items():
            for row in rows:
                value = row[field].strip().lower()

                if value in seen and seen[value] != split:
                    raise ValueError(
                        f"Leakage in {field} across splits"
                    )

                seen[value] = split

    return True


def print_summary(splits):
    print("Dataset loaded successfully")

    for name, rows in splits.items():
        labels = Counter(row["label"] for row in rows)

        print(f"\n{name.upper()}")
        print(f"Records: {len(rows)}")
        print(f"Labels: {dict(sorted(labels.items()))}")

    print("\nAll leakage checks passed")


def main():
    rows = load_dataset()
    splits = split_dataset(rows)
    check_leakage(splits)
    print_summary(splits)


if __name__ == "__main__":
    main()