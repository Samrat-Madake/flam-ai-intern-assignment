"""A-04: compare denominators using the same aligned GPT-2 counts."""

import csv
from pathlib import Path
import unicodedata

import tiktoken


PART_A = Path(__file__).resolve().parent
LANGUAGES = ("english", "hindi")


def main():
    tokenizer = tiktoken.get_encoding("gpt2")
    with (PART_A / "data/flores200_devtest.csv").open(encoding="utf-8", newline="") as source:
        messages = list(csv.DictReader(source))
    if [row["id"] for row in messages] != [str(i) for i in range(1, 1013)]:
        raise SystemExit("Expected the 1,012 original devtest IDs in order.")

    totals = {language: {"words": 0, "tokens": 0} for language in LANGUAGES}
    counts = []
    for message in messages:
        for language in LANGUAGES:
            text = unicodedata.normalize("NFC", message[language])
            words = len(text.split())
            if not words:
                raise SystemExit(f"Blank {language} text at ID {message['id']}.")
            tokens = len(tokenizer.encode(text))
            counts.append((message["id"], language, words, tokens))
            totals[language]["words"] += words
            totals[language]["tokens"] += tokens

    with (PART_A / "results/A-04-counts.csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(("id", "language", "words", "tokens"))
        writer.writerows(counts)

    metrics = {}
    for language, total in totals.items():
        tokens, words = total["tokens"], total["words"]
        per_word = tokens / words
        per_message = tokens / len(messages)
        metrics[language] = per_word, per_message
        print(f"{language}: {len(messages)} messages, {words} words, {tokens} tokens")
        print(f"  Tokens per word: {per_word:.6f}")
        print(f"  Tokens per matched message: {per_message:.6f}")

    eng_word, eng_message = metrics["english"]
    hin_word, hin_message = metrics["hindi"]
    word_gap = hin_word / eng_word
    message_gap = hin_message / eng_message
    print(f"Hindi/English gap per word: {word_gap:.6f}x")
    print(f"Hindi/English gap per matched message: {message_gap:.6f}x")
    print(f"Change in ratio (per message minus per word): {message_gap - word_gap:+.6f}x")


if __name__ == "__main__":
    main()
