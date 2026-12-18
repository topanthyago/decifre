# Como o Decifre funciona

[English](architecture.md) · **Português (Brasil)**

O editor e o serviço compartilham o reconhecedor de palavras. O editor Tk é uma janela independente. O serviço é o caminho que integra o dispositivo ao desktop.

| Etapa | Arquivo | Responsabilidade |
| --- | --- | --- |
| Lançamento | [decifre](../decifre), [sessao](../sessao) | Escolher Python, iniciar a unidade de usuário e distinguir um ou dois toques em Copilot. |
| Dispositivo | [touchpad.py](../touchpad.py), [contatos.py](../contatos.py) | Descobrir o touchpad pelo udev, ler eixos e reconstruir contatos pelos slots Linux. |
| Modos | [modos.py](../modos.py) | Alternar a captura, controlar a inclusão temporária do Niri e restaurar o modo na sessão. |
| Perfil | [layout.py](../layout.py) | Validar as teclas e os controles. Um perfil temporário em `DECIFRE_LAYOUT` tem prioridade sobre a configuração pessoal. |
| Gestos | [superficie.py](../superficie.py), [edicao.py](../edicao.py) | Distinguir escrita, correção, edição, rolagem, navegação, cursor e DJ. |
| Palavras | [gestos.py](../gestos.py), [vocabulario.py](../vocabulario.py), [modelo.py](../modelo.py) | Construir trajetos de referência, ordenar palavras e aplicar frequências locais. |
| Desktop | [teclado.py](../teclado.py), [ponteiro.py](../ponteiro.py), [acoes.py](../acoes.py) | Verificar a janela e a sessão, emitir eventos e chamar ações conhecidas do Niri e do Noctalia. |
| Som | [controladora.py](../controladora.py), [midi](../midi/) | Converter posição e movimento em notas e CC. O aplicativo de DJ interpreta o mapeamento e produz áudio. |
| Exibição | [previa.py](../previa.py), [previa.qml](../previa.qml), [Dj.qml](../Dj.qml) | Transmitir estado local, desenhar prévias e enviar a escolha de uma sugestão por número e identificador temporário. |

## Coordenadas e continuidade

- O sensor de referência mede 117 × 72 mm. O código normaliza os eixos do dispositivo para essa área e adiciona 1,5 mm por borda ao localizar os controles no papel.
- A escrita transforma os pontos em uma grade de dez colunas e três linhas. As bordas externas de 4% facilitam os toques extremos. A geometria das divisões no HTML acompanha a distância ponderada do reconhecedor.
- O dicionário reamostra trajetos em 32 pontos e restringe os candidatos pelas extremidades. A pontuação combina forma, comprimento e frequência. As listas independentes são combinadas na memória.
- O modo DJ fixa cada contato a um controle e a um canal desde o primeiro toque. A troca do deck afeta os contatos seguintes. A saída do modo deve soltar todas as notas. O scratch usa passos angulares relativos com um centro sem resposta para evitar saltos de direção.
- O serviço reutiliza a captura nas transições entre DJ e Swipe e aguarda a retirada dos dedos já apoiados. O modo ponteiro entrega o dispositivo ao compositor.

## Como escolher um teste

Use `test_layout.py` para o contrato do JSON, `test_decifre.py` para reconhecimento e Tk, `test_edicao.py` para correções, `test_superficie.py` para multitouch, `test_modos.py` para transições, `test_teclado.py` para foco e `test_controladora.py` para MIDI. O [teste do navegador](../scripts/test-molde.cjs) verifica importação, exportação e escala.

`./decifre --medir` mede o reconhecimento com trajetos sintéticos de 500 palavras. Esse resultado não inclui latência do hardware, do compositor ou do programa de áudio.
