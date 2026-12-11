"""A-03: isolate the starter script's NFC normalization step."""

from pathlib import Path
import unicodedata


STARTER = Path(__file__).resolve().parent / "starter_kit"


def main():
    path = STARTER / "fertility.py"
    source = path.read_text(encoding="utf-8")
    normalize = '            line = unicodedata.normalize("NFC", line)\n'
    if source.count(normalize) != 1:
        raise SystemExit("Expected one original NFC normalization statement.")

    baseline = {"__name__": "audit_baseline"}
    variant = {"__name__": "audit_variant"}
    exec(compile(source, str(path), "exec"), baseline)
    exec(compile(source.replace(normalize, ""), str(path), "exec"), variant)
    encode = baseline["load_tokenizer"]("gpt2")

    for spelling in ("caf\u00e9", "cafe\u0301"):
        normalized = unicodedata.normalize("NFC", spelling)
        print(f"{ascii(spelling)} -> {ascii(normalized)}: "
              f"code points {len(spelling)} -> {len(normalized)}, "
              f"GPT-2 tokens {len(encode(spelling))} -> {len(encode(normalized))}")

    means = {}
    for language in ("eng", "hin"):
        corpus = STARTER / "corpus_sample" / f"{language}_sample.txt"
        original_lines = baseline["read_lines"](corpus)
        unnormalized_lines = variant["read_lines"](corpus)
        old_mean, old_tpc = baseline["analyze"](original_lines, encode)
        new_mean, new_tpc = variant["analyze"](unnormalized_lines, encode)
        means[language] = old_mean, new_mean
        text_changes = []
        token_changes = []
        for number, (old, new) in enumerate(zip(original_lines, unnormalized_lines, strict=True), 1):
            if old != new:
                text_changes.append(number)
            if len(encode(old.lower())) != len(encode(new.lower())):
                token_changes.append(number)
        print(f"{language}: {len(original_lines)} lines; "
              f"changed text IDs {text_changes}; changed token count IDs {token_changes}")
        print(f"{language} mean tokens per word (NFC on -> off): "
              f"{old_mean:.6f} -> {new_mean:.6f} (delta {new_mean - old_mean:+.6f})")
        print(f"{language} mean tokens per code point (NFC on -> off): "
              f"{old_tpc:.6f} -> {new_tpc:.6f} (delta {new_tpc - old_tpc:+.6f})")

    old_eng, new_eng = means["eng"]
    old_hin, new_hin = means["hin"]
    old_ratio, new_ratio = old_hin / old_eng, new_hin / new_eng
    print(f"Hindi/English fertility ratio: {old_ratio:.6f} -> {new_ratio:.6f} "
          f"(delta {new_ratio - old_ratio:+.6f})")


if __name__ == "__main__":
    main()
