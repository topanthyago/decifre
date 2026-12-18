# Crie um layout para o Decifre

[English](README.md) · **Português (Brasil)**

Escolha **Português** no topo do molde. O editor agora salva `name`, `letters` e `symbols`. Os perfis antigos continuam funcionando.

O perfil JSON define as teclas, seus símbolos e a fileira de hotcues. O teclado, a prévia e a controladora usam a mesma disposição. O SVG serve para imprimir ou editar em um programa vetorial.

| Comece por | O que muda |
| --- | --- |
| [QWERTY](qwerty.json) | Perfil padrão com números no topo |
| [QWERTZ](qwertz.json) | Troca as posições de Y e Z |
| [Programação](programacao.json) | Aproxima parênteses, colchetes, chaves e operadores |
| [DJ invertido](dj-invertido.json) | Aproxima os hotcues 1 a 4 da mão direita e troca Sync e Loop de lado |

## Pelo navegador

1. Abra [molde.html](../molde.html) no computador e expanda **Personalizar layout**. Funciona sem servidor.
2. Escolha **Abrir JSON** e carregue um dos exemplos. Experimente trocar Y e Z. A prévia mantém a última versão válida enquanto uma tecla estiver repetida.
3. Marque **Camada DJ** para conferir os pads. Combine com **Só acréscimos** para esconder as letras.
4. Use **Baixar layout JSON** para salvar o perfil. Use **Baixar SVG da camada** para salvar o desenho visível em 120 × 75 mm. Os controles de escala do monitor não alteram as dimensões do SVG.
5. O navegador não grava as mudanças no serviço. Ative o JSON seguindo as instruções abaixo.

## Pelo editor de texto

Copie este exemplo para `layouts/local/meu.json`. A pasta `layouts/local/` é ignorada pelo Git.

```json
{
  "name": "Meu teclado",
  "letters": ["qwertyuiop", "asdfghjkl", "zxcvbnm"],
  "symbols": ["1234567890", "@#$%&*-+=", "!?/:;()"],
  "dj": "1234SL5678"
}
```

- **name** aceita de 1 a 60 caracteres legíveis.
- **letters** contém as 26 letras minúsculas de a a z, sem repetição. As três linhas têm 10, 9 e 7 teclas. Os acentos entram pelas alternativas e pelo dicionário.
- **symbols** segue os mesmos comprimentos. Cada posição recebe um caractere ASCII visível, sem espaços. Para uma barra invertida escreva `\\` no JSON. Para aspas duplas use `\"`.
- **dj** acompanha as dez posições da primeira linha de letras. Cada número de 1 a 8 aciona o hotcue correspondente. S sincroniza e L alterna o loop de quatro batidas. Use todos uma vez cada.

Por exemplo, para colocar uma interrogação na tecla Z, troque a última linha de símbolos por `"?!/:;()"`. Para começar com Sync e Loop à esquerda, use `"SL12345678"` em `dj`. O perfil não executa comandos. O arquivo deve ter até 16 KiB e usar UTF-8.

## Testar e ativar

Na raiz do projeto, confira o arquivo e abra uma prévia temporária no editor Tk.

```sh
./decifre --layout validar layouts/programacao.json
DECIFRE_LAYOUT="$PWD/layouts/programacao.json" ./decifre --editor
```

O editor mostra as letras. Confira os símbolos e pads no HTML. Para usar sua própria versão, substitua o caminho do exemplo pelo arquivo que você salvou. **Ativar substitui o perfil pessoal** em `~/.config/decifre/layout.json`. Guarde uma cópia dele se quiser recuperar suas escolhas. Um perfil inválido não substitui o anterior.

```sh
./decifre --layout ativar layouts/programacao.json
systemctl --user try-restart decifre-teclado.service
```

Reabra o editor se ele já estava aberto. Para restaurar o padrão, repita os dois comandos com `layouts/qwerty.json`. Também é possível usar `python3 layout.py validar arquivo.json` sem instalar as dependências do teclado.

## Moldes prontos para imprimir

[Teclado](svg/teclado.svg) · [DJ sobre o teclado](svg/dj.svg) · [Somente DJ](svg/dj-limpo.svg)

Imprima em escala de 100%, desative o ajuste à página e meça o retângulo antes de recortar. Na tela, alinhe as dimensões a uma folha marcada com as medidas do seu próprio touchpad. Trace com a mão leve, sem pressionar o painel.

O desenho de referência mede 120 × 75 mm e pressupõe uma área ativa de 117 × 72 mm centralizada. Alterar o tamanho do SVG muda o papel. Os parâmetros físicos do reconhecimento permanecem os do aparelho de referência. Para outra geometria, revise [contatos.py](../contatos.py), [edicao.py](../edicao.py), [controladora.py](../controladora.py) e o [molde](../molde.html). As áreas de edição e os quatro transportes permanecem fixos em todos os perfis.
