# Créditos

## Fonte das palavras e das frequências

**Leipzig Corpora Collection** (Universidade de Leipzig) — licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
As listas de palavras e as contagens de uso foram calculadas a partir de:

- `por-br_newscrawl_2011_1M` — notícias do Brasil, 2011, 1 milhão de frases
- `por_news_2024_1M` — notícias em português, 2024, 1 milhão de frases

Citação recomendada pelos autores:
D. Goldhahn, T. Eckart, U. Quasthoff. *Building Large Monolingual Dictionaries at the Leipzig Corpora Collection: From 100 to 200 Languages.* LREC 2012.
Download: https://wortschatz.uni-leipzig.de/en/download/Portuguese

## Usados só como ferramenta de conferência (nada deles é redistribuído)

- **VERO** — corretor ortográfico pt-BR do LibreOffice (LGPLv3 / MPL). Usado para conferir a grafia das palavras contadas. A lista do VERO não é copiada.
- **wordfreq** (Robyn Speer) — usado para identificar palavras comuns em inglês entre os nomes próprios.
- **spylls** (Victor Shepelev, MIT) — implementação do Hunspell em Python, usada para ler o VERO.

## Triagem

As palavras que o VERO não reconhece foram revisadas uma a uma por **Gerson Locci**, que decidiu o que entra como correto, o que entra como aceitável e o que sai. As decisões estão em `decisoes/triagem.tsv`.

## Licenças deste projeto

- Lista de palavras (pasta `saida/` e `decisoes/`): **CC BY 4.0** — veja `LICENSE`
- Scripts (pasta `scripts/`): **MIT** — veja `LICENSE-scripts`
