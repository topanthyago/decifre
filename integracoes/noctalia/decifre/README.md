# Decifre

Widget `decifre_mini` e painel `laptopan/decifre:panel` para o teclado em `~/decifre`. Clique na miniatura para configurar os dois dedos ou use o botão direito para alternar a prévia. O serviço Luau acompanha o estado da sessão em `$XDG_RUNTIME_DIR/decifre-barra.json`. O Decifre mantém as preferências em `~/.config/decifre/gestos.json`.

O atalho Super + Ctrl + F8 equivale a `noctalia msg panel-toggle laptopan/decifre:panel`. Super + Shift + F8 executa `~/decifre/decifre --previa`. Super + Alt + F8 executa `~/decifre/decifre --treino`. A prévia em Quickshell usa uma superfície Wayland separada que não recebe foco. O guia de distâncias, gestos, testes e modos está em `~/decifre/README.md`.

Use `noctalia plugins lint user-home/config/apps/noctalia/plugins/decifre` e confira `noctalia msg config-get bar.default.center`. A preferência de barra no estado do Noctalia pode sobrepor a lista declarativa.

O Quickshell mostra até três alternativas acima da barra da tela interna por 18 segundos, mesmo com a prévia fechada. As palavras ficam fora do estado do Noctalia e somem ao sair do Swipe. Dois toques em Copilot ativam a controladora DJ e um toque retorna ao modo anterior. Os botões enviam apenas a posição e o identificador temporário da sugestão para o teclado. O mesmo resultado é obtido tocando no número da faixa superior. Segure o espaço para ver 123 ou mantenha uma letra pressionada para ver o símbolo que sairá ao soltar.
