# Controladora DJ

[English](dj.md) · **Português (Brasil)**

No [molde](../molde.html), marque **Camada DJ** para ver as linhas roxas sobre o QWERTY. Use **Só acréscimos** para ver apenas o novo desenho. As medidas partem do canto superior esquerdo do papel de 120 × 75 mm. O centro do vinil fica a 35 mm da esquerda e a 45 mm do topo, com raio de 18,5 mm.

**Copilot duas vezes em até 350 ms** liga o DJ. Um toque volta ao modo de escrita ou ponteiro de onde você veio. O Noctalia também oferece o botão DJ. **Super + Shift + F8** oculta ou mostra a miniatura do modo atual. A miniatura DJ mostra o deck selecionado e as ações enviadas, sem ler o estado do programa. Os faders são absolutos e podem saltar para a posição tocada. Antes de tocar ao vivo, confira o volume e os efeitos no aplicativo.

| Região | Função | MIDI decimal |
| --- | --- | --- |
| 1, 2, 3 e ⌫ no topo | Seleciona qual deck usa a área principal | Canal 1, 2, 3 ou 4 |
| Q W E R e U I O P | Hotcues 1 a 8 | Notas 36–43 |
| T e Y | Sync e loop de 4 batidas | Notas 46 e 49 |
| Esquerda do vinil | Tempo, com encaixe no centro | CC 16 |
| Vinil | Encoste e gire. Solte para sair do scratch | Nota 48 e CC 17 relativo, centro 64, 360 passos por volta |
| À direita do vinil | Volume e parâmetro do efeito rápido | CC 7 e 18 |
| Quatro linhas à direita | Play e Cue dos decks 1–4, de cima para baixo, sem trocar o principal | Notas 44 e 45 no canal da linha |
| Vírgula e ponto | Pré-escuta e liga/desliga do efeito rápido no deck principal | Notas 47 e 50 |
| Espaço | Crossfader global com encaixe no centro | CC 8 no canal 1 |

Até cinco contatos podem atuar juntos. Cada dedo mantém seu controle e canal até levantar, mesmo ao mudar o seletor. Um segundo dedo no mesmo controle é ignorado. Saindo do DJ, o serviço solta as notas e encerra o scratch. A seleção do deck é local e não altera o foco do aplicativo.

O ELAN não expõe pressão nem área de contato. A altura do primeiro toque define a velocidade da nota do pad, de 1 a 127. Deslizar para cima aumenta a intensidade e para baixo diminui. Clicar fisicamente com um dedo leva o valor ao máximo. O círculo cresce na miniatura. A expressão usa os **CC 20–27** independentes e zera ao soltar. Por padrão os hotcues são disparos simples. Para modular um efeito, associe um desses CC no aplicativo. O canal de expressão não dispara o hotcue de novo.

## Mapeamento dos aplicativos

Com o serviço ativo e o sequenciador ALSA disponível, procure a porta **Decifre DJ**. O teclado mantém a porta disponível durante as trocas de modo. O mapeamento usa os canais 1 a 4 para os decks e o canal 1 para o crossfader. A tabela mostra o [perfil padrão](../layouts/qwerty.json). O campo `dj` permite reordenar os pads e os botões de Sync e Loop.

1. Copie [Decifre DJ.midi.xml](../midi/Decifre%20DJ.midi.xml) e [Decifre-DJ.js](../midi/Decifre-DJ.js) para a mesma pasta. Preserve ambos os nomes. O JavaScript implementa o scratch com 360 passos por volta.
2. **OpenDJ** · Coloque o par em `added-mappings/` dentro da pasta de configuração ativa do aplicativo. Se o reconhecimento pelo nome da porta falhar, selecione **Decifre DJ** nas configurações de controladoras.
3. **Mixxx** · Coloque o par em `controllers/` dentro do perfil usado pelo Mixxx. Em **Preferências → Controladoras → Decifre DJ**, selecione o mapeamento, habilite a porta e aplique.
4. Ative quatro decks no aplicativo para usar todas as linhas. Confira o lado A/B de cada canal, a pré-escuta e o efeito rápido. Se os dois programas estiverem escutando a porta, ambos poderão responder.

## Primeira passagem

Com o volume baixo e uma faixa de teste no deck 1, selecione 1 e faça um círculo no disco. O dedo precisa sair do vinil para encerrar o scratch. Selecione 2 e toque no Play da linha 1. A seleção deve continuar no deck 2. Deslize o volume do deck 2 e confira o fader correspondente. A miniatura mostra o último comando enviado, sem confirmação do software de áudio.

Para verificar a descoberta da porta e a sintaxe do mapeamento em versões do OpenDJ com a ferramenta de linha de comando, use

```sh
grep 'Decifre DJ' /proc/asound/seq/clients
opendj mapping validate "midi/Decifre DJ.midi.xml"
```

O arquivo XML cobre 77 vínculos. A expressão dos pads usa uma faixa de CC separada e fica livre para aprendizado MIDI. Testes de mensagens não medem o som, a latência do motor de áudio ou a resposta física do papel.
