# FLORES-200 evaluation corpus

Source: [Meta's original FLORES-200 release](https://github.com/facebookresearch/flores/blob/main/flores200/README.md), licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Cite the NLLB Team et al., [No Language Left Behind](https://arxiv.org/abs/2207.04672) (2022), and Goyal et al., [The FLORES-101 Evaluation Benchmark](https://doi.org/10.1162/tacl_a_00474) (2022). The prepared CSVs use the same license.

The final corpus uses all **1,012 devtest message IDs** in English (`eng_Latn`), Hindi (`hin_Deva`), Kannada (`kan_Knda`), and Tamil (`tam_Taml`). IDs are one-based line numbers within the original split. The archive metadata lists 351 Wikibooks, 341 Wikinews, and 320 Wikivoyage rows. The separate smoke-check CSV contains the first 10 dev IDs.

The script checks each source file and the metadata against the published split size before matching lines by ID. It trims leading and trailing whitespace and preserves casing, punctuation, internal whitespace, and Unicode. A blank translation excludes the whole ID. No rows were dropped in either run.

**Limits.** These are translations of published text. Results may differ on casual chat, code-mixed text, or production requests. Translated versions can also differ in detail and fluency, as the dev spot-check showed. The counts represent this fixed benchmark sample and do not establish production cost.

## Recreate the final CSV

Download the [original release archive](https://tinyurl.com/flores200dataset) once as `flores200.tar.gz` in the submission root. From that folder, run this command with Python 3.11. The script uses the standard library.

```powershell
python partA/prepare_corpus.py --archive flores200.tar.gz --split devtest --output partA/data/flores200_devtest.csv
```

- Original archive SHA-256: `b8b0b76783024b85797e5cc75064eb83fc5288b41e9654dabc7be6ae944011f6`
- Final CSV SHA-256: `edbd5174cfa93020c637d1e849d373aaeb02af49ffbc8433bb57c8a03f065289`
