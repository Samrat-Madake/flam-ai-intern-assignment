"""A-02: measure the starter script's lowercasing effect."""

from pathlib import Path


STARTER = Path(__file__).resolve().parent / "starter_kit"


def main():
    path = STARTER / "fertility.py"
    source = path.read_text(encoding="utf-8")
    lowercase = "        line = line.lower()\n"
    if source.count(lowercase) != 1:
        raise SystemExit("Expected one original lowercasing statement.")

    baseline = {"__name__": "audit_baseline"}
    variant = {"__name__": "audit_variant"}
    exec(compile(source, str(path), "exec"), baseline)
    exec(compile(source.replace(lowercase, ""), str(path), "exec"), variant)
    encode = baseline["load_tokenizer"]("gpt2")

    means = {}
    for language in ("eng", "hin"):
        lines = baseline["read_lines"](STARTER / "corpus_sample" / f"{language}_sample.txt")
        old_mean, old_tpc = baseline["analyze"](lines, encode)
        new_mean, new_tpc = variant["analyze"](lines, encode)
        means[language] = old_mean, new_mean
        text_changes = 0
        token_count_changes = 0
        for number, text in enumerate(lines, 1):
            lowered = text.lower()
            if lowered == text:
                continue
            text_changes += 1
            old_count, new_count = len(encode(lowered)), len(encode(text))
            if old_count != new_count:
                token_count_changes += 1
                print(f"{language} line {number}: {old_count} -> {new_count} tokens "
                      f"({new_count - old_count:+d}) | {text}")

        print(f"{language}: casing differs on {text_changes}/{len(lines)} lines; "
              f"token counts differ on {token_count_changes}/{len(lines)}.")
        print(f"{language} mean tokens per word: {old_mean:.6f} -> {new_mean:.6f} "
              f"(delta {new_mean - old_mean:+.6f})")
        print(f"{language} mean tokens per code point: {old_tpc:.6f} -> {new_tpc:.6f} "
              f"(delta {new_tpc - old_tpc:+.6f})")

    old_eng, new_eng = means["eng"]
    old_hin, new_hin = means["hin"]
    old_ratio, new_ratio = old_hin / old_eng, new_hin / new_eng
    print(f"Hindi/English fertility ratio: {old_ratio:.6f} -> {new_ratio:.6f} "
          f"(delta {new_ratio - old_ratio:+.6f})")


if __name__ == "__main__":
    main()
