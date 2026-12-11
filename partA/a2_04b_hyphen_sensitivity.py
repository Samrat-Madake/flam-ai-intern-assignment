"""A-04b: split on whitespace and ASCII hyphens, then re-encode with GPT-2."""

import argparse
from collections import Counter
import csv
from pathlib import Path
import unicodedata

import tiktoken


PART_A = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--word-count-only", action="store_true", help="Keep the saved GPT-2 token counts")
    args = parser.parse_args()
    tokenizer = None if args.word_count_only else tiktoken.get_encoding("gpt2")
    with (PART_A / "data/flores200_devtest.csv").open(encoding="utf-8", newline="") as source:
        messages = {row["id"]: row for row in csv.DictReader(source)}
    with (PART_A / "results/A-04-counts.csv").open(encoding="utf-8", newline="") as source:
        counts = list(csv.DictReader(source))
    expected = {(message_id, language) for message_id in messages for language in ("english", "hindi")}
    if len(messages) != 1012 or len(counts) != len(expected) or {
        (row["id"], row["language"]) for row in counts
    } != expected:
        raise SystemExit("Expected one saved count for each English and Hindi devtest message.")

    totals = {language: Counter() for language in ("english", "hindi")}
    for row in counts:
        message_id, language = row["id"], row["language"]
        sentence = unicodedata.normalize("NFC", messages[message_id][language])
        old_words = len(sentence.split())
        if old_words != int(row["words"]):
            raise SystemExit(f"A-04 word count mismatch for {language} ID {message_id}.")
        words = sentence.replace("-", " ").split()
        rewritten = " ".join(words)
        new_words = len(words)
        old_tokens = int(row["tokens"])
        new_tokens = old_tokens if tokenizer is None else len(tokenizer.encode(rewritten))
        total = totals[language]
        total.update(
            old_words=old_words,
            new_words=new_words,
            old_tokens=old_tokens,
            new_tokens=new_tokens,
            word_counts_changed=int(old_words != new_words),
            token_counts_changed=int(old_tokens != new_tokens),
        )
        if message_id == "1" and language == "english":
            token_display = str(old_tokens) if args.word_count_only else f"{old_tokens} -> {new_tokens}"
            print(f"English ID 1: {old_words} -> {new_words} words; "
                  f"{token_display} GPT-2 tokens")

    per_word = {}
    for language, total in totals.items():
        old_tokens, new_tokens = total["old_tokens"], total["new_tokens"]
        old_rate = old_tokens / total["old_words"]
        new_rate = new_tokens / total["new_words"]
        per_word[language] = old_rate, new_rate
        word_changes = f"{total['word_counts_changed']}/{len(messages)} word counts changed"
        token_changes = f"{total['token_counts_changed']}/{len(messages)} token counts changed"
        print(f"{language}: {word_changes}" if args.word_count_only else f"{language}: {word_changes}; {token_changes}")
        print(f"  Total words: {total['old_words']} -> {total['new_words']}")
        if not args.word_count_only:
            print(f"  Total tokens: {old_tokens} -> {new_tokens}")
        print(f"  Tokens per word: {old_rate:.6f} -> {new_rate:.6f}")
        old_per_message = old_tokens / len(messages)
        new_per_message = new_tokens / len(messages)
        message_display = (f"{old_per_message:.6f} (same for both rules)" if args.word_count_only
                           else f"{old_per_message:.6f} -> {new_per_message:.6f}")
        print(f"  Tokens per message: {message_display}")

    old_eng, new_eng = per_word["english"]
    old_hin, new_hin = per_word["hindi"]
    print(f"Hindi/English ratio per word: {old_hin / old_eng:.6f}x -> {new_hin / new_eng:.6f}x")
    old_message_gap = totals["hindi"]["old_tokens"] / totals["english"]["old_tokens"]
    new_message_gap = totals["hindi"]["new_tokens"] / totals["english"]["new_tokens"]
    ratio_display = (f"{old_message_gap:.6f}x (same)" if args.word_count_only
                     else f"{old_message_gap:.6f}x -> {new_message_gap:.6f}x")
    print(f"Hindi/English ratio per message: {ratio_display}")


if __name__ == "__main__":
    main()
