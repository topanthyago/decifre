# Decifre

[English](README.md) · **Português (Brasil)**

O idioma padrão é inglês. Após a instalação, execute `./decifre --language pt-BR` para usar a interface e o dicionário em português. A troca reinicia o serviço se estiver ativo. No molde offline, escolha **Português** no topo.

**Escreva por gestos e controle quatro decks de DJ no touchpad do notebook.** O Decifre combina um molde de papel, reconhecimento local de palavras em português e uma porta MIDI para OpenDJ e Mixxx.

| Teclado por gestos | Controladora DJ |
| --- | --- |
| [![Teclado com símbolos e três áreas de correção](layouts/svg/teclado.svg)](docs/uso.md) | [![Controladora com disco, faders e quatro transportes](layouts/svg/dj.svg)](docs/dj.pt-BR.md) |

[Instalação](docs/instalacao.md) · [Guia de uso](docs/uso.md) · [Criar um layout](layouts/README.pt-BR.md) · [MIDI e DJ](docs/dj.pt-BR.md) · [Contribuir](CONTRIBUTING.pt-BR.md)

## Experimente primeiro no navegador

[Baixe o projeto em ZIP](https://github.com/topanthyago/decifre/archive/refs/heads/main.zip), extraia a pasta e abra **[molde.html](molde.html)** no navegador. Funciona offline, sem instalação. O molde tem 120 × 75 mm. Confira a escala com uma folha marcada antes de copiar.

Abra **Personalizar layout** para editar letras, símbolos e pads. Salve o JSON para usar no Decifre ou baixe o SVG para imprimir. Há [quatro perfis prontos](layouts/README.pt-BR.md), incluindo uma versão para programação e outra com os primeiros hotcues à direita.

## No Linux

```sh
git clone https://github.com/topanthyago/decifre.git ~/decifre
cd ~/decifre
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
./decifre --language pt-BR
./decifre --editor
```

O editor precisa do Tk e de uma sessão gráfica com X11 ou XWayland. Teste o traço **O → L → A** com o mouse. Em NixOS, o lançador também pode preparar as dependências com [runtime.nix](runtime.nix). Para digitar em outros aplicativos, siga a [configuração de sessão e os passos de recuperação](docs/instalacao.md).

## Um toque, um traço ou dois dedos

| Modo | O que fazer |
| --- | --- |
| **Swipe** | Toque para digitar. Deslize pelas letras de uma palavra e levante. Até três alternativas aparecem acima da barra por 18 segundos. |
| **Gestos em Swipe** | Mova dois dedos juntos para controlar o ponteiro. Afaste-os para navegar entre janelas e áreas de trabalho ou para rolar. |
| **DJ** | Selecione o deck no topo. Use o vinil, os oito hotcues e os faders. Play e Cue ficam disponíveis para os quatro decks. |
| **Ponteiro** | Devolva o touchpad ao Niri. As sugestões desaparecem. |

Com os [atalhos de exemplo](integracoes/niri.py), **Copilot** alterna Swipe e ponteiro. **Dois toques** abrem o DJ. **Ctrl + Copilot** desliga ou retoma o touchpad. **Super + Alt + F8** inicia o treino sem enviar teclas.

## Compatibilidade e privacidade

O serviço global foi desenvolvido em Linux com Niri, Wayland e systemd. Quickshell exibe as prévias e sugestões. O [plugin do Noctalia](integracoes/noctalia/decifre/README.pt-BR.md) é opcional. O aparelho de referência é um MSI Venture 16 AI com touchpad ELAN 04F3:3282 de cinco contatos. Outros modelos podem exigir ajustes de geometria ou de driver.

O ELAN de referência não informa pressão nem área dos dedos. A intensidade MIDI varia com a posição vertical e o clique. A validação com mensagens MIDI e gestos simulados não substitui o teste de áudio e do toque no aparelho.

O reconhecimento roda no computador. O modelo pessoal só aprende com os arquivos que você escolher. As correções usam Backspace na janela em foco. Evite selecioná-las depois de mudar o cursor ou digitar com outro teclado. [Dados e privacidade](docs/privacidade.md)

## Licença

O código, os moldes e os exemplos originais seguem a [licença MIT](LICENSE). Os [dicionários e listas de terceiros](dados/README.pt-BR.md) conservam as licenças e os créditos de origem.
