# Vocabulário e licenças

[English](README.md) · **Português (Brasil)**

A [licença MIT do Decifre](../LICENSE) vale para o código original e para a lista de abreviações criada no projeto. Cada fonte externa abaixo conserva seus próprios termos. Os arquivos das listas externas são distribuídos sem alterações. O Decifre combina, filtra e pondera as entradas em memória.

| Arquivo | Fonte e atribuição | Licença |
| --- | --- | --- |
| [en_50k.txt](en_50k.txt) | [FrequencyWords, Hermit Dave](https://github.com/hermitdave/FrequencyWords/blob/master/content/2018/en/en_50k.txt), com base no OpenSubtitles 2018 | [CC BY-SA 4.0](licencas/CC-BY-SA-4.0.txt) |
| [pt_50k.txt](../pt_50k.txt) | [FrequencyWords, Hermit Dave](https://github.com/hermitdave/FrequencyWords/blob/master/content/2018/pt/pt_50k.txt), com base no OpenSubtitles 2018 | [CC BY-SA 4.0](licencas/CC-BY-SA-4.0.txt) |
| [ptbr.tsv](ptbr.tsv) | [palavras-ptbr, Gerson Locci](https://github.com/gelocci/palavras-ptbr), com dados da Leipzig Corpora Collection. Consulte os [créditos originais](CREDITOS.md). | [CC BY 4.0](LICENSE) |
| [pt_BR.dic](pt_BR.dic) | [VERO do LibreOffice](https://github.com/LibreOffice/dictionaries/tree/master/pt_BR), Raimundo Santos Moura e colaboradores. Consulte o [aviso original](README_pt_BR.txt). O Decifre usa os verbetes diretamente, sem expandir afixos. | [LGPLv3](licencas/LGPL-3.0-only.txt) e [MPL](licencas/MPL-2.0.txt), conforme aviso original |
| [conversa.txt](conversa.txt) | Pequena lista pública de abreviações e expressões brasileiras, escrita para o Decifre | [MIT](../LICENSE) |

Os textos adicionais de licença vêm do [catálogo SPDX](https://github.com/spdx/license-list-data/tree/main/text). Para conferir os arquivos distribuídos, execute na raiz do repositório

```sh
sha256sum -c dados/SHA256SUMS
```

Para incluir termos só para você, crie `pessoal.txt` para português ou `personal-en.txt` para inglês na raiz. Esse arquivo e os textos usados para treinar o modelo local não fazem parte do vocabulário distribuído.
