# Como contribuir

[English](CONTRIBUTING.md) · **Português (Brasil)**

Você pode começar com um [layout](layouts/README.pt-BR.md), uma correção de documentação ou um exemplo de gesto que falha. Para propor uma mudança, [abra uma issue](https://github.com/topanthyago/decifre/issues/new/choose) com o resultado esperado e os passos para reproduzir. Use exemplos de texto fictícios.

## Um layout novo

1. Faça um fork e crie uma branch para a mudança.
2. Abra `molde.html`, expanda **Personalizar layout** e carregue um JSON da pasta `layouts/`.
3. Salve seu perfil em `layouts/nome-curto.json`. Use um nome que explique a diferença. Por exemplo, `dj-invertido.json`.
4. Execute `./decifre --layout validar layouts/nome-curto.json`. Confira também a camada DJ. Inclua uma linha no catálogo em `layouts/README.pt-BR.md` explicando quem se beneficia.
5. Se o perfil exigir outra geometria física, descreva as medidas do papel e do sensor antes de mudar o reconhecimento. Veja a [arquitetura](docs/arquitetura.md).

## Código e testes

Prepare o [ambiente Linux](docs/instalacao.md). Para verificar o vocabulário e testar sem capturar o dispositivo, execute na raiz

```sh
sha256sum -c dados/SHA256SUMS
./decifre --teste
shellcheck decifre sessao
git diff --check
```

Os testes usam o perfil padrão mesmo quando há um perfil pessoal ativo. O teste gráfico do editor precisa de X11 ou XWayland. Em uma máquina sem tela, use `xvfb-run -a ./decifre --teste` para incluí-lo.

Para testar o molde com Node.js e Chromium, use

```sh
npm install --ignore-scripts --no-save --package-lock=false playwright@1.57.0
npx playwright install chromium
node scripts/test-molde.cjs
```

Se já tem Chrome, pode pular a instalação do Chromium e usar `CHROME="$(command -v google-chrome)" node scripts/test-molde.cjs`. Para atualizar os três SVGs de referência após mudar a geometria, execute `node scripts/test-molde.cjs --exportar` e revise os arquivos.

Para mudanças no desktop, valide o KDL gerado com `niri validate -c arquivo.kdl` e o plugin com `noctalia plugins lint integracoes/noctalia/decifre`. Para MIDI, teste toque, manutenção e soltura, inclusive durante a troca de deck. Confira o [guia DJ](docs/dj.pt-BR.md).

## Antes de abrir o pull request

- Agrupe cada mudança coerente em um commit com mensagem descritiva. Prefira uma alteração que outra pessoa consiga reproduzir.
- Inclua testes para o caso corrigido. Diga quais verificações usaram simulação e quais usaram touchpad ou áudio real.
- Confira `git diff --cached` e a lista de arquivos. Deixe de fora conversas, modelos pessoais, capturas privadas e caminhos locais.
- Para alterações nos dicionários, registre a origem, a licença e os hashes em [dados](dados/README.pt-BR.md). Não inclua históricos pessoais.
- As contribuições originais seguem a [licença MIT](LICENSE). Os dados de terceiros mantêm as respectivas licenças.
