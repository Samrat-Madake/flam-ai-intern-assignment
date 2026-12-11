"""Compare tokenizers on the aligned FLORES-200 dev pilot or full devtest split."""

import argparse
import csv
from importlib.metadata import version
import json
from pathlib import Path
import unicodedata

from huggingface_hub import HfApi, snapshot_download
import tiktoken
from transformers import AutoTokenizer


PART_A = Path(__file__).resolve().parent
LANGUAGES = ("english", "hindi", "kannada", "tamil")
CANDIDATES = {
    "sarvam-1": "sarvamai/sarvam-1",
    "muril": "google/muril-base-cased",
    "indicbert-v2": "ai4bharat/IndicBERTv2-MLM-only",
    "xlm-roberta": "FacebookAI/xlm-roberta-base",
}
TOKENIZER_FILES = (
    "config.json", "tokenizer.json", "tokenizer_config.json", "special_tokens_map.json",
    "added_tokens.json", "vocab.txt", "vocab.json", "merges.txt", "*.model",
)


def load_encoders(cache_dir, local_files_only, revisions, candidates):
    gpt2 = tiktoken.get_encoding("gpt2")

    def encode_gpt2(text):
        ids = gpt2.encode_ordinary(text)
        # Bytes retain pieces that split a Unicode code point across tokens.
        pieces = [repr(piece) for piece in gpt2.decode_tokens_bytes(ids)]
        return ids, pieces, 0

    yield "gpt2", "tiktoken:gpt2", version("tiktoken"), encode_gpt2
    for name in candidates:
        repo = CANDIDATES[name]
        revision = revisions.get(name)
        if revision is None:
            if local_files_only:
                raise SystemExit("Run once online to record the tokenizer revisions.")
            revision = HfApi().model_info(repo, token=False).sha
        snapshot = cache_dir / name / revision
        if not local_files_only:
            snapshot_download(repo, revision=revision, allow_patterns=TOKENIZER_FILES,
                              local_dir=snapshot, token=False)
        if not snapshot.is_dir():
            raise SystemExit(f"Tokenizer files missing at {snapshot}. Run once online.")
        tokenizer = AutoTokenizer.from_pretrained(
            snapshot, use_fast=name != "muril", local_files_only=True, trust_remote_code=False
        )

        def encode_hf(text):
            ids = tokenizer.encode(text, add_special_tokens=False, truncation=False)
            return ids, tokenizer.convert_ids_to_tokens(ids), ids.count(tokenizer.unk_token_id)

        yield name, repo, revision, encode_hf


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-dir", required=True, type=Path)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--split", choices=("dev", "devtest"), default="dev")
    args = parser.parse_args()

    pilot = args.split == "dev"
    filename = "flores200_dev_smoke.csv" if pilot else "flores200_devtest.csv"
    expected_messages = 10 if pilot else 1012
    with (PART_A / "data" / filename).open(encoding="utf-8", newline="") as source:
        messages = list(csv.DictReader(source))
    if [row["id"] for row in messages] != [str(i) for i in range(1, expected_messages + 1)]:
        raise SystemExit(f"Expected FLORES-200 {args.split} IDs 1 through {expected_messages}.")
    texts = [
        (row["id"], language, unicodedata.normalize("NFC", row[language]))
        for language in LANGUAGES for row in messages
    ]
    if any(not text.split() for _, _, text in texts):
        raise SystemExit("Messages must be complete in all four languages.")

    results = PART_A / "results"
    revision_file = results / "A-05-tokenizer-revisions.json"
    pinned = json.loads(revision_file.read_text(encoding="utf-8")) if revision_file.exists() else {}
    if not pilot and "indicbert-v2" not in pinned:
        raise SystemExit("The full run requires the IndicBERT v2 revision from the pilot.")
    candidates = CANDIDATES if pilot else ("indicbert-v2",)
    revisions, details, summary = {}, [], []
    for name, repo, revision, encode in load_encoders(args.cache_dir, args.offline, pinned, candidates):
        if name != "gpt2":
            revisions[name] = revision
        english_tokens = None
        for language in LANGUAGES:
            rows = []
            for message_id, row_language, text in texts:
                if row_language != language:
                    continue
                ids, pieces, unknowns = encode(text)
                if not ids:
                    raise SystemExit(f"{name} returned no tokens for {language} ID {message_id}.")
                record = {
                    "tokenizer": name, "language": language, "id": message_id,
                    "words": len(text.split()), "code_points": len(text),
                    "utf8_bytes": len(text.encode("utf-8")), "tokens": len(ids),
                    "unknown_tokens": unknowns,
                }
                if pilot:
                    record.update(token_ids=json.dumps(ids), pieces=json.dumps(pieces, ensure_ascii=False))
                rows.append(record)
            details.extend(rows)
            tokens = sum(row["tokens"] for row in rows)
            words = sum(row["words"] for row in rows)
            byte_count = sum(row["utf8_bytes"] for row in rows)
            unknown_messages = sum(row["unknown_tokens"] > 0 for row in rows)
            if language == "english":
                english_tokens = tokens
            summary.append({
                "tokenizer": name, "source": repo, "revision": revision, "language": language,
                "messages": len(rows), "total_tokens": tokens,
                "tokens_per_message": round(tokens / len(rows), 6),
                "tokens_per_word": round(tokens / words, 6),
                "ratio_to_english": round(tokens / english_tokens, 6),
                "utf8_bytes_per_token": round(byte_count / tokens, 6),
                "messages_with_unknown_tokens": unknown_messages,
                "messages_with_unknown_tokens_pct": 100 * unknown_messages / len(rows),
                "mean_tokens_per_code_point": round(
                    sum(row["tokens"] / row["code_points"] for row in rows) / len(rows), 6
                ),
            })
        print(f"{name}: {repo} at {revision}, {expected_messages * len(LANGUAGES)} encodings")

    run_name = "A-05-pilot" if pilot else "A-06-devtest"
    write_csv(results / f"{run_name}-summary.csv", summary)
    write_csv(results / f"{run_name}-counts.csv", details)
    if pilot:
        revision_file.write_text(json.dumps(revisions, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
