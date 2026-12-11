"""A-01: isolate the starter script's word-counting rule."""

from pathlib import Path


STARTER = Path(__file__).resolve().parent / "starter_kit"


def main():
    path = STARTER / "fertility.py"
    source = path.read_text(encoding="utf-8")
    original_rule = 'words = line.split(" ")'
    if source.count(original_rule) != 1:
        raise SystemExit("Expected one original word-counting expression.")

    baseline = {"__name__": "audit_baseline"}
    variant = {"__name__": "audit_variant"}
    exec(compile(source, str(path), "exec"), baseline)
    exec(compile(source.replace(original_rule, "words = line.split()"), str(path), "exec"), variant)
    encode = baseline["load_tokenizer"]("gpt2")

    example = "i  like tea."
    before, _ = baseline["analyze"]([example], encode)
    after, _ = variant["analyze"]([example], encode)
    print(f"{example!r}: {len(encode(example))} tokens, 4 -> 3 words")
    print(f"Tokens per word: {before:.6f} -> {after:.6f}\n")

    means = {}
    for language in ("eng", "hin"):
        lines = baseline["read_lines"](STARTER / "corpus_sample" / f"{language}_sample.txt")
        old_mean, old_tpc = baseline["analyze"](lines, encode)
        new_mean, new_tpc = variant["analyze"](lines, encode)
        means[language] = old_mean, new_mean
        for number, text in enumerate(lines, 1):
            line = text.lower()
            old_count, new_count = len(line.split(" ")), len(line.split())
            if old_count != new_count:
                print(f"{language} line {number}: {len(encode(line))} tokens, "
                      f"{old_count} -> {new_count} words")
        print(f"{language} mean tokens per word: {old_mean:.6f} -> {new_mean:.6f} "
              f"(delta {new_mean - old_mean:+.6f})")
        print(f"{language} mean tokens per code point: {old_tpc:.6f} -> {new_tpc:.6f}")

    old_eng, new_eng = means["eng"]
    old_hin, new_hin = means["hin"]
    old_ratio, new_ratio = old_hin / old_eng, new_hin / new_eng
    print(f"Hindi/English fertility ratio: {old_ratio:.6f} -> {new_ratio:.6f} "
          f"(delta {new_ratio - old_ratio:+.6f})")


if __name__ == "__main__":
    main()
