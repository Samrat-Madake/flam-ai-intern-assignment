"""Prepare an aligned four-language CSV from the original FLORES-200 archive."""

import argparse
from collections import Counter
import csv
from pathlib import Path
import tarfile


LANGUAGES = {
    "english": "eng_Latn",
    "hindi": "hin_Deva",
    "kannada": "kan_Knda",
    "tamil": "tam_Taml",
}
SPLIT_SIZES = {"dev": 997, "devtest": 1012}


def read_member(archive, name):
    member = archive.getmember(f"./flores200_dataset/{name}")
    with archive.extractfile(member) as source:
        return source.read().decode("utf-8").splitlines()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--split", required=True, choices=SPLIT_SIZES)
    parser.add_argument("--limit", type=int, help="Check only the first N source IDs")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    expected = SPLIT_SIZES[args.split]
    if args.limit is not None and not 1 <= args.limit <= expected:
        parser.error(f"--limit must be between 1 and {expected}")

    with tarfile.open(args.archive, "r:gz") as archive:
        columns = {
            language: read_member(archive, f"{args.split}/{code}.{args.split}")
            for language, code in LANGUAGES.items()
        }
        metadata = list(csv.DictReader(
            read_member(archive, f"metadata_{args.split}.tsv"), delimiter="\t"
        ))

    counts = {language: len(lines) for language, lines in columns.items()}
    counts["metadata"] = len(metadata)
    if any(count != expected for count in counts.values()):
        raise SystemExit(f"Expected {expected} rows per file. Found {counts}.")

    rows = []
    dropped = []
    domains = Counter()
    selected = args.limit or expected
    # FLORES IDs are the original one-based source line numbers within a split.
    for index in range(selected):
        source_id = index + 1
        texts = {language: lines[index].strip() for language, lines in columns.items()}
        if not all(texts.values()):
            dropped.append(source_id)
            continue
        rows.append({"id": source_id, **texts})
        domains[metadata[index]["domain"]] += 1

    if not rows:
        raise SystemExit("No complete aligned rows found.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=["id", *LANGUAGES], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    print(f"{args.split}: checked {selected}, kept {len(rows)}, dropped {len(dropped)}")
    print(f"Source file row counts: {counts}")
    print(f"Domains retained: {dict(sorted(domains.items()))}")
    print(f"Dropped IDs: {dropped}")
    print(f"Output: {args.output}")


if __name__ == "__main__":
    main()
