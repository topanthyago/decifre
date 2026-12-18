# Privacidade e dados locais

[English](privacy.md) · **Português (Brasil)**

A preferência fica em `~/.config/decifre/language`. Em inglês, os arquivos pessoais equivalentes são `personal-en.txt` e `~/.local/share/decifre/pairs-en.json`.

O Decifre processa os contatos do touchpad e reconhece palavras localmente. A instalação pode acessar a rede para baixar dependências. O teclado funciona offline depois da instalação.

O serviço consulta a janela em foco e o estado de bloqueio da sessão. Para escrever, envia texto ou atalhos ao aplicativo ativo. Não lê o texto do campo, a área de transferência nem os eventos do teclado físico. Ele não sabe se você mudou de campo dentro da mesma janela. Use as sugestões antes de mover o cursor ou continuar pelo teclado físico.

## Onde os dados ficam

| Local | Conteúdo | Como controlar |
| --- | --- | --- |
| `pessoal.txt` na raiz | Termos com prioridade extra | Arquivo opcional ignorado pelo Git. Edite e reinicie o serviço. |
| `~/.local/share/decifre/pares.json` | Palavras e pares com contagens do treino local | O treino explícito substitui o modelo. Mova o arquivo para outro local e reinicie para desativá-lo. |
| `~/.config/decifre/layout.json` | Nome do perfil, letras, símbolos e ordem DJ | Instale outro perfil ou volte ao QWERTY. |
| `~/.config/decifre/gestos.json` | Distância entre dedos e ações escolhidas | Reponha os padrões pelo painel ou com `./decifre --padrao`. |
| `$XDG_RUNTIME_DIR/decifre-barra.json` | Modo, ajustes e regiões discretas para o Noctalia | As palavras ficam fora desse arquivo. |
| `$XDG_RUNTIME_DIR/decifre-previa.sock` | Sugestões temporárias, estado da controladora e, com a prévia ligada, pontos do gesto | Mude para o ponteiro antes de digitar informação sensível ou compartilhar a tela. |

**A prévia e as sugestões são independentes.** Esconder o desenho do teclado não esconde as alternativas acima da barra. Elas duram até 18 segundos e somem ao sair do Swipe.

A porta MIDI é local. Outros aplicativos conectados a ela podem receber os controles do modo DJ. O modo de treino do Swipe não envia teclas. Ele não serve como simulador de áudio.

Para relatar um problema, use texto fictício. Não anexe conversas exportadas, o modelo pessoal ou imagens da sessão inteira. Guarde arquivos de treino fora do projeto ou na pasta ignorada `local/`.
