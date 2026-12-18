# Decifre no Noctalia

[English](README.md) · **Português (Brasil)**

O plugin Luau usa a API 32. O widget `decifre_mini` lê o estado temporário de `$XDG_RUNTIME_DIR/decifre-barra.json`. O painel `laptopan/decifre:panel` chama `~/decifre/decifre` para mudar o modo e as preferências.

- **Clique** abre os ajustes de modo, distâncias e ações.
- **Clique direito** mostra ou oculta a prévia do modo atual.
- **Super + Ctrl + F8** abre o mesmo painel com os atalhos de exemplo.

Quickshell exibe as alternativas acima da barra por até 18 segundos, mesmo com a prévia fechada. As palavras não entram no arquivo de estado do Noctalia.

Consulte a [instalação](../../../docs/instalacao.md) e o [guia de uso](../../../docs/uso.md). Para validar o plugin a partir da raiz, execute `noctalia plugins lint integracoes/noctalia/decifre`.
