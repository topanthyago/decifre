# Como usar o Decifre

[English](usage.md) · **Português (Brasil)**

O idioma padrão é inglês. Após a instalação, execute `./decifre --language pt-BR` para usar a interface e o dicionário em português. A troca reinicia o serviço se estiver ativo. No molde offline, escolha **Português** no topo.

Para retornar ao inglês, use `./decifre --language en`. Os dados pessoais ficam separados por idioma.

Em uma sessão nova, o serviço começa em **Swipe**. Os atalhos abaixo pressupõem a [integração com o Niri](instalacao.md). O mouse externo continua independente. Retire os dedos do touchpad antes de trocar de modo. Uma notificação indica o resultado.

| Atalho | Ação |
| --- | --- |
| **Copilot** | Alterna entre ponteiro e Swipe. Se estiver desligado, retoma o último modo. |
| **Copilot duas vezes** | Entra no DJ. Pressione uma vez para voltar. |
| **Ctrl + Copilot** ou **Super + F8** | Desliga o touchpad ou retoma o último modo. |
| **Super + Shift + F8** | Mostra ou oculta a prévia do Swipe ou do DJ. |
| **Super + Ctrl + F8** | Abre ou fecha os ajustes no Noctalia. |
| **Super + Alt + F8** | Entra ou sai do treino sem executar ações. |
| **Super + Enter** | Abre o terminal. |

Veja também a [controladora DJ](dj.pt-BR.md) e o [guia de personalização](../layouts/README.pt-BR.md). As posições a seguir correspondem ao perfil QWERTY padrão.

## Escrita em Swipe

Toque de leve para digitar uma letra ou deslize por O → L → A e levante para escrever “olá” com espaço. Uma pausa de 160 ms perto de uma letra favorece a repetição dentro da palavra, como em “pressa”. O Decifre insere a primeira hipótese. As três alternativas seguintes ficam por até 18 segundos acima da barra do Noctalia da tela interna, mesmo com a prévia fechada. Selecione pelo número no alto do touchpad ou pelos botões flutuantes. Ao sair do Swipe ou mudar de janela, as alternativas somem. O ajuste de pontuação vale por cinco segundos. Acentos também podem aparecer após letras individuais.

| Onde | Toque leve | Clique físico ou gesto |
| --- | --- | --- |
| Letras | Letra | Clique físico ou segure por 550 ms e solte para inserir o símbolo |
| Centro da base | Espaço | Clique físico seleciona a 2ª alternativa disponível. Se não houver, não edita |
| Em toda a base | Vírgula, espaço e ponto | Arraste 4 mm por caractere ou 6 mm por linha. Vire sem soltar para mudar de eixo, inclusive acima da faixa |
| Canto superior esquerdo (12 × 9 mm) | Esc | Envia Escape ao aplicativo em foco |
| À esquerda do A (⇥) | Aplica a próxima sugestão visível e volta à original após a última. Sem sugestões, envia Tab | Clique físico envia Tab diretamente ao aplicativo para autocompletar ou navegar |
| À direita do L | Shift+Enter | O aplicativo decide como interpretar o atalho |
| Antigos espaços, junto de Z e M | Shift para a próxima inicial e Enter | Segure Shift por 500 ms para Caps. Toque nele para cancelar |
| ⌫ no canto superior direito | Apaga um caractere | Segure sem clicar por 450 ms para apagar continuamente, com intervalo de 100 ms. O clique físico envia Ctrl+Backspace uma vez para apagar a palavra anterior |
| Faixa superior restante | Correções 1, 2 e 3 | A seleção substitui a última entrada do Decifre |

Para vários símbolos, mantenha o espaço parado por 320 ms até ver **123** na barra. Com o outro dedo, toque nas letras uma de cada vez e solte o espaço por último. Se mover o dedo pela base antes de usar o segundo, entrará no controle do cursor. Os gestos comuns de dois dedos continuam disponíveis quando os dedos chegam juntos.

~~~text
Q W E R T Y U I O P     1 2 3 4 5 6 7 8 9 0
 A S D F G H J K L       @ # $ % & * - + =
   Z X C V B N M           ! ? / : ; ( )
~~~

**Cuidado ao corrigir.** O serviço verifica o bloqueio e a janela em foco. Ele não lê o texto do aplicativo, o teclado físico nem a área de transferência. As substituições usam Backspace, inclusive ao encaixar ponto ou vírgula antes do espaço automático. Corrija imediatamente, antes de usar outro teclado, trocar de campo ou mover o cursor com outro mouse na mesma janela. O serviço não detecta essas mudanças. Enter pode enviar mensagens ou executar comandos. Use o treino para praticar sem saída e pause o Swipe ao digitar dados sensíveis ou compartilhar a tela.

## Gestos no modo Swipe

A separação inicial entre os centros dos dedos define a função até o fim do gesto. Os limites abaixo são ajustáveis. Use **Super + Alt + F8** para ver a distância e testar movimentos sem digitar, clicar, rolar ou mudar de janela. O treino entra no modo Swipe e abre a prévia. Use o mesmo atalho para voltar à escrita. Trocar de modo também encerra o treino.

| Dedos | Movimento | Ação inicial |
| --- | --- | --- |
| Um | Toque ou deslize | Letra ou palavra |
| Dois, até 24 mm | Mover juntos, tocar ou pressionar fisicamente e mover | Ponteiro, clique ou arrasto |
| Dois, acima de 24 e abaixo de 48 mm | Toque breve | Clique direito |
| Dois, separação média | ← ou → | Foco na coluna vizinha do Niri |
| Dois, separação média | ↑ ou ↓ | Workspace acima ou abaixo |
| Dois, separação média | ↖ ou ↗ | Visão geral ou aplicativos |
| Dois, separação média | ↙ ou ↘ | Área de transferência ou central de controle |
| Dois, separação média | Fechar ou abrir a pinça | Visão geral ou aplicativos |
| Dois, 48 mm ou mais | Mover na horizontal ou vertical | Rolagem |
| Três ou mais | Tocar antes de soltar | Cancelar o gesto em curso. Movimentos já feitos não são revertidos. |

Os gestos de navegação exigem 13 mm de deslocamento do centro dos dois dedos ou de variação de abertura da pinça. A ação é confirmada ao tirar o primeiro dedo. Volte ao ponto inicial antes de soltar para desistir. Para o clique, toque por até 260 ms. Comece com os dois dedos quase ao mesmo tempo.

### Barra, ajustes e prévia

Na barra do Noctalia, clique na miniatura do teclado do Decifre. Verde indica Swipe, azul indica ponteiro, laranja indica DJ, amarelo indica treino e cinza indica desligado. O botão direito mostra ou oculta a prévia. Ela aparece no canto inferior direito da tela do notebook sem receber cliques nem foco. O teclado flutuante mostra a tecla, o traço ou a distância entre os dedos e a ação prevista. Oculte a prévia antes de compartilhar a tela ou digitar dados sensíveis.

Em **Distâncias e mouse**, ajuste as faixas, o deslocamento mínimo e a velocidade. Em **Ações dos gestos**, use − e + para escolher uma ação para cada direção e pinça, inclusive trocar de monitor, abrir o menu Touch se o plugin opcional estiver instalado ou não executar ação. Os ajustes são gravados em `~/.config/decifre/gestos.json`. Desative **Gestos ativos** para usar só a escrita. O botão **Restaurar padrões** repõe os limites e o mapa originais.

A barra lê o estado do modo em `$XDG_RUNTIME_DIR/decifre-barra.json` na memória temporária da sessão. Com a prévia ligada, recebe também as regiões tocadas, apagadas ao soltar. As sugestões e as coordenadas precisas são transmitidas para o Quickshell por socket local. A prévia e o treino iniciam desligados ao reiniciar o serviço.

## Molde em papel

Com o papel já colado, escolha **Só acréscimos com medidas**. As letras e divisões originais permanecem nas mesmas coordenadas. As duas faixas têm 9 mm de altura. Os cortes superiores ficam a 12, 34, 68 e 102 mm da esquerda e os inferiores a 20 e 100 mm. Os atalhos laterais ocupam 10 mm de cada lado, de 31 a 50,7 mm do topo.

Abra [molde.html](../molde.html) no ultrawide LG de 29″ em 2560 × 1080. O arquivo funciona offline. Desligue o touchpad com **Ctrl + Copilot** e use o canto de uma folha fina para marcar a largura e a altura do touchpad. Compare as marcas com o contorno preto na tela e ajuste os dois eixos antes de abrir o **Modo de cópia**. Trace sem pressionar o painel, recorte longe da tela e retome com **Copilot**. Se aparecer “Ponteiro”, pressione **Copilot** outra vez para escrever. A sensibilidade através do papel precisa ser testada no aparelho.

O molde usa o contorno de 120 × 75 mm [medido no Venture 16 AI A2HMTG](https://www.notebookcheck.net/MSI-Venture-16-AI-A2HMTG-laptop-review-Basic-budget-business.1240255.0.html) e a área ativa de 117 × 72 mm declarada pelo ELAN 04F3:3282. A centralização do sensor e o raio dos cantos são estimativas. Se o mapeamento mudar, confira o SVG com `Frames.feed`, `KEYS`, `nearest` e as regiões de `edicao.zone`.

## Controle

O Niri inicia `./decifre` em `~/.config/niri/config.kdl`. Use `./decifre --estado` para consultar o modo, `--trocar` para alternar entre ponteiro e Swipe e `--alternar` para desligar ou retomar. Para escolher diretamente, use `./decifre --ponteiro`, `./decifre --swipe`, `./decifre --dj` ou `./decifre --desligado`.

Para controlar a interface, use `./decifre --previa`, `./decifre --treino` e `./decifre --gestos`. O comando `./decifre --ajuste:near:+` aumenta o limite do mouse em 1 mm.

O serviço de usuário `decifre-teclado` mantém o dicionário carregado nos quatro modos. Só abre o ELAN em Swipe ou DJ. O Niri lê o touchpad apenas em modo ponteiro, conforme o arquivo temporário `$XDG_RUNTIME_DIR/decifre-touchpad.kdl`. O modo é restaurado se o serviço reiniciar na mesma sessão. O serviço termina com a sessão gráfica.

## Editor opcional

`./decifre --editor` abre o editor para visualizar o perfil ativo e testar alternativas com o mouse externo. Para testar a captura local com F8, selecione antes o modo Desligado com Ctrl + Copilot. Esc encerra a captura local. Use 1 a 5 para escolher uma sugestão local e Ctrl+Shift+C para copiar tudo. O editor não salva o texto ao fechar.

## Reconhecimento local

O serviço global usa os slots multitouch do primeiro touchpad identificado pelo udev. O ELAN deste MSI possui cinco slots e área ativa de 117 × 72 mm. O editor opcional continua usando ABS_X, ABS_Y e BTN_TOUCH. Os 4% externos de cada lado facilitam alcançar as bordas. O algoritmo reamostra cada caminho em 32 pontos, compara extremidades, extensão e forma com tolerância local e usa a frequência publicada da palavra para ordenar hipóteses próximas. Caminhos iguais podem representar palavras distintas. O índice agrupa os traços pelas extremidades e armazena coordenadas em oito bits. Não há serviço de IA remoto, gravação de toques ou treino automático.

Para incluir vocabulário, adicione uma palavra por linha em `pessoal.txt` e reinicie. O dicionário de deslizes aceita letras que se reduzem a A–Z após retirar acentos. Palavras compostas com hífen e formas de uma única tecla podem ser digitadas manualmente.

### Treinar com texto escolhido

O modelo estatístico pessoal é opcional. Exporte somente as conversas que deseja incluir para texto simples UTF-8. O exemplo abaixo lê os arquivos indicados, substitui o modelo anterior e reinicia o serviço se estiver ativo. O reinício desliga o treino e a prévia.

~~~sh
~/decifre/decifre --aprender ~/Documentos/conversa.txt ~/Documentos/vocabulario.txt
~~~

O filtro aceita palavras de 2 a 32 letras. São necessárias três ocorrências. Ele guarda até 8 mil palavras e até 20 mil pares com as contagens em `~/.local/share/decifre/pares.json` (permissão 600). Os pares podem conter informações privadas. Nenhuma conversa é procurada ou importada automaticamente. Para desligar, mova esse arquivo para fora dessa pasta e reinicie com `systemctl --user restart decifre-teclado.service`. Os pares ajustam apenas hipóteses de deslizes próximos à última palavra na mesma janela, dentro dos cinco segundos. O treino com Super + Alt + F8 é uma simulação de gestos independente.

### Referências de interação

A seleção de uma alternativa segue a [ajuda do Gboard](https://support.google.com/gboard/answer/2811346?hl=pt-BR). A pausa para letras duplas e as alternativas depois de deslizar foram inspiradas no [Flow do SwiftKey](https://support.microsoft.com/en-gb/swiftkey-keyboard/what-is-flow-and-how-do-i-enable-it-with-microsoft-swiftkey-keyboard). O projeto também usa como referências a [pesquisa do Google em trackpads](https://research.google/pubs/hotstrokes-word-gesture-shortcuts-on-a-trackpad/) e a [implementação aberta do FlorisBoard](https://github.com/florisboard/florisboard/blob/main/app/src/main/kotlin/dev/patrickgold/florisboard/ime/text/gestures/StatisticalGlideTypingClassifier.kt). Os pesos e a implementação do Decifre são próprios.

O touchpad ELAN 04F3:3282 expõe BTN_LEFT, cinco contatos e posições. O kernel dispõe de CONFIG_HID_HAPTIC, mas o dispositivo não declara a página de uso háptica 0x0E ou efeitos EV_FF. O clique físico é entrada. O retorno programável atual é visual.
