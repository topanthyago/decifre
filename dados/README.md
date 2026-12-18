# Vocabulary and licenses

**English** · [Português (Brasil)](README.pt-BR.md)

The [Decifre MIT license](../LICENSE) covers original code and the project’s own informal vocabulary. The following external files are distributed unchanged under their original terms. Decifre filters, merges and weights entries in memory for the selected language. Upstream credits and notices remain in their original language.

| File | Source and attribution | License |
| --- | --- | --- |
| [en_50k.txt](en_50k.txt) | [FrequencyWords by Hermit Dave](https://github.com/hermitdave/FrequencyWords/blob/master/content/2018/en/en_50k.txt), based on OpenSubtitles 2018 | [CC BY-SA 4.0](licencas/CC-BY-SA-4.0.txt) |
| [pt_50k.txt](../pt_50k.txt) | [FrequencyWords by Hermit Dave](https://github.com/hermitdave/FrequencyWords/blob/master/content/2018/pt/pt_50k.txt), based on OpenSubtitles 2018 | [CC BY-SA 4.0](licencas/CC-BY-SA-4.0.txt) |
| [ptbr.tsv](ptbr.tsv) | [palavras-ptbr by Gerson Locci](https://github.com/gelocci/palavras-ptbr), with data from the Leipzig Corpora Collection. See [original credits](CREDITOS.md) | [CC BY 4.0](LICENSE) |
| [pt_BR.dic](pt_BR.dic) | [LibreOffice VERO](https://github.com/LibreOffice/dictionaries/tree/master/pt_BR) by Raimundo Santos Moura and contributors. Decifre reads entries without expanding affixes. See [original notice](README_pt_BR.txt) | [LGPLv3](licencas/LGPL-3.0-only.txt) and [MPL](licencas/MPL-2.0.txt) as stated upstream |
| [conversa.txt](conversa.txt) | Brazilian abbreviations and informal expressions written for Decifre | [MIT](../LICENSE) |

Additional license texts come from the [SPDX catalog](https://github.com/spdx/license-list-data/tree/main/text). Run `sha256sum -c dados/SHA256SUMS` from the project root to verify the distributed files.

Add private terms to `personal-en.txt` for English or `pessoal.txt` for Portuguese in the project root. These files and personal training texts are excluded from the distributed vocabulary.
