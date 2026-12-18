# Instalação e recuperação

[English](installation.md) · **Português (Brasil)**

O idioma padrão é inglês. Após a instalação, execute `./decifre --language pt-BR` para usar a interface e o dicionário em português. A troca reinicia o serviço se estiver ativo. No molde offline, escolha **Português** no topo.

O [molde](../molde.html) funciona sozinho. O editor Tk testa a escrita com o mouse. O serviço global captura o touchpad e envia eventos à janela em foco. Faça a primeira configuração com outro mouse ou com acesso ao terminal pelo teclado.

## 1. Prepare o ambiente

Use Linux, Python 3.10 ou superior, Bash 5 e Git. Os comandos assumem uma cópia em `~/decifre`.

```sh
git clone https://github.com/topanthyago/decifre.git ~/decifre
cd ~/decifre
```

**NixOS com nixpkgs no NIX_PATH**. O lançador cria `.runtime` automaticamente se encontrar `nix-build`. Para construir antes de iniciar, execute

```sh
nix-build runtime.nix -o .runtime
```

**Outras distribuições**. Instale os pacotes de ambiente virtual, Tk e ALSA da sua distribuição. Em Debian e Ubuntu, os pacotes usuais são `python3-venv`, `python3-tk`, `libasound2-dev` e, caso seja preciso compilar extensões, `python3-dev` e `build-essential`.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

O lançador procura primeiro `.runtime`, depois `.venv`. Para testar em uma janela, execute `./decifre --editor`. Use o mouse externo. F8 tenta capturar o touchpad para o editor e Esc libera a captura. O comando `./decifre --teste` usa eventos simulados.

## 2. Confira o dispositivo antes de capturar

```sh
./decifre --dispositivo
```

O programa procura o primeiro dispositivo marcado pelo udev como touchpad. A consulta abre o dispositivo somente para leitura. O serviço também exige multitouch Linux do tipo B, com slots, identificadores de contato e posições absolutas por dedo. Verifique a identificação antes de prosseguir se houver vários touchpads.

O usuário da sessão precisa ter permissão de leitura no dispositivo. Se aparecer “Permission denied”, verifique as permissões do touchpad e a sessão local com o administrador da máquina. Evite executar o Decifre como root ou liberar indiscriminadamente todos os dispositivos de entrada.

## 3. Integre ao Niri

O serviço requer Niri com suporte a inclusão opcional de configuração e a ponteiro virtual, systemd de usuário, logind, udevadm, flock, notify-send e wtype. Para XWayland instale xdotool. Para sugestões e prévias, instale Quickshell com o executável `qs`. O modo DJ requer o sequenciador MIDI ALSA. O [ambiente Nix](../runtime.nix) fornece Python, NumPy, Tk, python-rtmidi, wtype e xdotool.

No terminal da sessão Niri, gere o exemplo. **Revise o arquivo e resolva conflitos de atalhos antes de incluir.** O script imprime os caminhos absolutos desta máquina. Guarde o fragmento na sua configuração local.

```sh
mkdir -p ~/.config/niri
python3 integracoes/niri.py > ~/.config/niri/decifre.kdl
niri validate -c ~/.config/niri/decifre.kdl
```

Se já existir um arquivo com esse nome, gere em outro caminho para comparar. Adicione ao nível principal de `~/.config/niri/config.kdl`

```kdl
include "decifre.kdl"
```

O fragmento inclui o arquivo de modo temporário da sua sessão. O exemplo pressupõe que Copilot envia `Mod+Shift+F23`. Se seu teclado não usar essa combinação, escolha outra tecla para `--trocar`. O atalho do painel depende do Noctalia.

```sh
niri validate -c ~/.config/niri/config.kdl && niri msg action load-config-file
./decifre --treino
./decifre --estado
```

No treino, confira os gestos com a prévia. Pressione **Super + Alt + F8** para sair do treino. Para usar o ponteiro normal, execute `./decifre --ponteiro`. Quando tudo funcionar, descomente `spawn-at-startup` no fragmento se quiser iniciar automaticamente no próximo login.

## 4. Noctalia opcional

Para a versão do Noctalia com plugins Luau e API 32, combine o exemplo abaixo com as seções existentes do seu TOML. Use o caminho absoluto da pasta [integracoes/noctalia](../integracoes/noctalia/). Preserve os plugins e widgets que já usa. O plugin chama `~/decifre/decifre`.

```toml
[plugins]
enabled = ["laptopan/decifre"]

[[plugins.source]]
kind = "path"
location = "/home/USUARIO/decifre/integracoes/noctalia"
name = "decifre"

[widget.decifre_mini]
type = "laptopan/decifre:mini"
```

Inclua `"decifre_mini"` na lista de widgets da barra desejada. Se já instalou uma cópia do plugin com o mesmo ID, mantenha uma única origem. Confira a configuração antes de recarregar.

```sh
noctalia plugins lint integracoes/noctalia/decifre
noctalia config validate ~/.config/noctalia/config.toml && noctalia msg config-reload
```

## Recuperar o ponteiro e remover a integração

Retire os dedos do touchpad. Para liberar a captura antes de parar o serviço, execute

```sh
~/decifre/decifre --ponteiro
systemctl --user stop decifre-teclado.service
```

Se o serviço tiver falhado, remova somente o arquivo **temporário** do modo e peça ao Niri para reler a configuração.

```sh
systemctl --user stop decifre-teclado.service
rm -f -- "$XDG_RUNTIME_DIR/decifre-touchpad.kdl"
niri msg action load-config-file
```

Remova o include e os atalhos que você adicionou para desinstalar a integração. As preferências e o modelo pessoal ficam separados do serviço. Consulte [privacidade](privacidade.md) antes de decidir o que guardar.

Para diagnosticar um erro, consulte `systemctl --user status decifre-teclado.service` e `journalctl --user -u decifre-teclado.service -n 30`. Revise o conteúdo antes de compartilhar.
