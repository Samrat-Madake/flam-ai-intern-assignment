"""Compare the 3  example sentences before and after NFC."""

import unicodedata

import tiktoken


def main():
    tokenizer = tiktoken.get_encoding("gpt2")
    examples = {
        "Plain, one space": "i love to go to cafe on sundays",
        "Accent stored together": "i love to go to caf\u00e9 on sundays",
        "Accent stored separately": "i love to go to cafe\u0301 on sundays",
    }
    for label, text in examples.items():
        normalized = unicodedata.normalize("NFC", text)
        before = tokenizer.encode(text)
        after = tokenizer.encode(normalized)
        print(f"{label}: {ascii(text)}")
        print(f"  NFC changed text: {text != normalized}")
        print(f"  Code points: {len(text)} -> {len(normalized)}")
        print(f"  GPT-2 token count: {len(before)} -> {len(after)}")


if __name__ == "__main__":
    main()


r"""
# OUTPUT 

(.venv) PS C:\Users\DELL\OneDrive\Documents\ChatGPT\FLAM Round 1> python .\partA\demo_cafe_nfc.py
Plain, one space: 'i love to go to cafe on sundays'
  NFC changed text: False
  Code points: 31 -> 31
  GPT-2 token count: 9 -> 9
  
Accented single unicode - café  : 'i love to go to caf\xe9 on sundays'
  NFC changed text: False
  Code points: 31 -> 31
  GPT-2 token count: 9 -> 9

Accented separate unicode - café  : 'i love to go to cafe\u0301 on sundays'
  NFC changed text: True
  Code points: 32 -> 31
  GPT-2 token count: 11 -> 9
(.venv) PS C:\Users\DELL\OneDrive\Documents\ChatGPT\FLAM Round 1> 

"""

"""
# OBSERVATION 

cafe without an accent: NFC leaves it alone. 9 → 9 tokens.
café with é stored as one code point: It’s already in NFC form. 9 → 9 tokens.
café with e and the accent stored separately: NFC combines them into é. The sentence goes from 32 → 31 code points and 11 → 9 tokens.
"""
