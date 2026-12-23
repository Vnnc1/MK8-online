# Linux amd64 · 0.9.0 (experimental)

[Início](../../README.pt-BR.md) · [English](../en/LINUX.md) · **Português (Brasil)**

**Comece aqui** — Baixe o [AppImage][appimage] e o [arquivo SHA-256][checksum] na mesma pasta. Mantenha os nomes originais.

| Requisito | O que é preciso |
| --- | --- |
| CPU e GPU | Processador Intel ou AMD de 64 bits e placa de vídeo com driver Vulkan 1.3 |
| Sistema | glibc 2.39 ou mais recente e WebKitGTK 4.1. A compilação é feita no Ubuntu 24.04 LTS. |
| Sistemas antigos | No Ubuntu 22.04, Debian 12 ou Mint 21, use o Ubuntu 24.04 no [Distrobox](#steam-deck-ubuntu-via-distrobox). |

## Instalação

- **Ubuntu 24.04** — [Confira e abra o AppImage](#iniciar). Se faltar o WebKitGTK, instale primeiro o pacote `libwebkit2gtk-4.1-0`. O launcher pode pedir autorização para instalar as ferramentas de compilação depois.
- **Steam Deck** — Comece no modo desktop e siga as [instruções do Distrobox](#steam-deck-ubuntu-via-distrobox). A primeira configuração leva de 5 a 15 minutos e ocupa cerca de 2 GB.
- **Outras distribuições** — Confira as [bibliotecas da sua distribuição](#outras-distribuições-arch-cachyos-fedora) e [inicie o AppImage](#iniciar).

Prefere o [pacote tar.gz][tar]? Baixe também o [arquivo SHA-256][tarsum] e siga os [passos para o tar.gz](#pacote-targz).

### Iniciar

Abra um terminal na pasta do download. Se a verificação falhar, pare e baixe os dois arquivos de novo.

```sh
sha256sum -c MK8-online-0.9.0-linux-x86_64.AppImage.sha256 &&
chmod +x MK8-online-0.9.0-linux-x86_64.AppImage &&
./MK8-online-0.9.0-linux-x86_64.AppImage
```

Sem FUSE:

```sh
./MK8-online-0.9.0-linux-x86_64.AppImage --appimage-extract-and-run
```

Quando o instalador abrir, escolha pastas graváveis para o launcher e os dados. Se já houver outro AppImage de mesmo nome com conteúdo diferente, escolha outra pasta para o programa. Uma cópia idêntica pode ser reutilizada.

**Próximo passo** — [Prepare o jogo e crie um Mii](GUIDE.md#instalar-e-jogar). O Ubuntu pode [pedir autorização](#pacotes-do-ubuntu-2404) para instalar ferramentas.

**Janela em branco ou fechamento imediato?** Abra o AppImage pelo terminal e guarde a primeira mensagem de erro. Se ela mencionar o WebKitGTK, confira os pacotes do seu sistema abaixo. Se o contêiner bloquear a execução em /tmp, [troque a pasta temporária](#contêineres-com-tmp-montado-com-noexec).

Por padrão, os dados ficam em `$XDG_DATA_HOME/MK8-online` ou `~/.local/share/MK8-online`. Mantenha o launcher e os dados em pastas com permissão de gravação. Ao pedir ajuda, informe a distribuição, a GPU, o driver e o modo de jogo e inclua o [relatório do launcher](GUIDE.md#relatar-um-problema).

### Steam Deck: Ubuntu via Distrobox

> [!NOTE]
> Novo na 0.7.1 e **ainda em testes**: o fluxo foi conferido no Linux com substitutos do Distrobox, não num Steam Deck físico. O jogo continua experimental. Se algo falhar, relate com o texto da janela de terminal e o relatório de **Suporte**.

1. No modo desktop, [confira o download](#iniciar) e abra o AppImage.
2. Aceite criar o ambiente Ubuntu 24.04. A janela de terminal mostra o progresso (cerca de 2 GB, de 5 a 15 minutos, uma única vez).
3. Siga [Instalar e jogar](GUIDE.md#instalar-e-jogar) para preparar o jogo e salvar um Mii. Na versão 0.9.0, para jogar sem conta, abra **Jogar** e escolha **Iniciar offline** na seta ao lado de **Iniciar jogo**. Se usa a [versão em desenvolvimento](GUIDE.md#conexão-durante-o-jogo), escolha **Jogar → Iniciar jogo**.
4. Para iniciar partidas solo no modo de jogo, abra a Steam no modo desktop e escolha **Adicionar um jogo → Adicionar um jogo não-Steam → MK8-online — Jogar**. Use **MK8-online** para abrir o launcher.

<details>
<summary><strong>O que o Distrobox instala e como funcionam os atalhos</strong></summary>

No Bazzite e em outros sistemas OSTree com Distrobox, o AppImage oferece o ambiente Ubuntu mesmo quando o launcher já abre no sistema. O WebKitGTK permite abrir a janela, mas a preparação também precisa de compiladores.

Ao abrir o pacote num sistema imutável (SteamOS, Bazzite, Fedora Atomic) com Distrobox, o AppRun:

- cria o contêiner `mk8-ubuntu` a partir de `docker.io/library/ubuntu:24.04` na primeira abertura, depois de perguntar, com as bibliotecas do launcher, os compiladores e os drivers Vulkan do Mesa (os mesmos pacotes da lista do Ubuntu acima);
- instala os pacotes ausentes em **Ferramentas** com sudo sem senha dentro do contêiner;
- executa o launcher dentro dele em toda abertura, inclusive pelo menu e pela Steam (`MK8_DISTROBOX` escolhe outro nome de contêiner; `MK8_NO_DISTROBOX=1` desliga isso);
- cria duas entradas no menu quando o launcher é instalado: **MK8-online** e **MK8-online — Jogar**, que inicia o modo Solo direto.

Um contêiner criado à mão com as instruções antigas (`distrobox create --name mk8-ubuntu --image docker.io/library/ubuntu:24.04`) é usado como está.

</details>

### Pacotes do Ubuntu 24.04

**Preparar jogo** pode pedir autorização pelo sistema para instalar os pacotes que faltam. A preparação continua após a verificação. Se cancelar, tente de novo quando quiser. Se a autorização gráfica estiver indisponível ou o APT falhar, execute o comando indicado no erro e tente novamente.

<details>
<summary><strong>Pacotes do Ubuntu para instalação manual ou compilação do código-fonte</strong></summary>

Para instalar os pacotes manualmente ou compilar a partir do código-fonte, use a lista completa abaixo. Mantenha instalado o driver Vulkan da sua GPU.

```sh
sudo apt update
sudo apt install build-essential clang lld llvm cmake pkg-config python3.12-venv curl ca-certificates \
  libarchive-tools zstd file libwebkit2gtk-4.1-dev libgtk-3-dev libayatana-appindicator3-dev \
  librsvg2-dev libdbus-1-dev libvulkan-dev libshaderc-dev libavcodec-dev libavformat-dev \
  libavutil-dev libswscale-dev libx11-dev libxext-dev libxfixes-dev libxrandr-dev libxcursor-dev \
  libxi-dev libxss-dev libxtst-dev libwayland-dev libxkbcommon-dev libasound2-dev libpulse-dev \
  libpipewire-0.3-dev libdecor-0-dev libudev-dev fonts-dejavu-core
```

Se a etapa de ferramentas precisar compilar o SDL, instale o CMake e os pacotes de desenvolvimento de vídeo e áudio no ambiente de build. A lista do Ubuntu acima inclui esses pacotes. Para outras distribuições, consulte as [dependências de compilação do SDL no Linux](https://wiki.libsdl.org/SDL3/README-linux#build-dependencies).

Para usar a fonte alternativa do sistema, instale a DejaVu Sans no ambiente em que você executa o jogo. O pacote é `fonts-dejavu-core` no Ubuntu e Debian, `ttf-dejavu` no Arch e CachyOS e `dejavu-sans-fonts` no Fedora.

</details>

### Outras distribuições (Arch, CachyOS, Fedora)

No Fedora, instale as bibliotecas com `sudo dnf install webkit2gtk4.1 bsdtar`. Em sistemas imutáveis como Bazzite e SteamOS, [use o Distrobox](#steam-deck-ubuntu-via-distrobox) para preparar e jogar. O jogo precisa das bibliotecas do ambiente em que foi compilado.

<details>
<summary><strong>Pacotes de compilação do Arch e CachyOS</strong></summary>

No Arch, os pacotes de compilação equivalentes são:

```sh
sudo pacman -S --needed base-devel clang lld llvm cmake ninja pkgconf curl vulkan-headers vulkan-icd-loader shaderc ffmpeg webkit2gtk-4.1 libx11 libxext libxrandr libxcursor libxi libxss wayland wayland-protocols libxkbcommon libdecor alsa-lib libpulse pipewire ttf-dejavu
```

</details>

<details>
<summary><strong>Detecção e recuperação do Python 3.12</strong></summary>

A etapa de ferramentas precisa de um **Python 3.12** de 64 bits. O launcher procura `MK8_PYTHON312`, `python3.12`, um `python3` que seja 3.12 e as instalações do pyenv, uv e asdf. Se não encontrar nenhum, como no Debian 13, que traz só o Python 3.13, ele baixa um CPython 3.12.16 privado do python-build-standalone (35 MB), confere o tamanho e o SHA-256 e o guarda em `local/` sem alterar o sistema. Para indicar um interpretador específico, abra o launcher com `MK8_PYTHON312=/caminho/para/python3.12`.

Mantenha essa instalação do Python disponível, pois o ambiente de ferramentas usa links simbólicos para ela. Se a instalação deixar um ambiente incompleto, tente **Preparar jogo** de novo. A preparação preserva o ambiente antigo em `local/python-incomplete-*/`, no diretório da versão ativa, e cria um novo.

</details>

### Pacote tar.gz

Na pasta do download, confira o arquivo e extraia o conteúdo em um local que permita gravação e execução. Use as mesmas bibliotecas do AppImage.

```sh
sha256sum -c MK8-online-0.9.0-linux-x86_64.tar.gz.sha256 &&
tar -xzf MK8-online-0.9.0-linux-x86_64.tar.gz &&
./MK8-online/AppRun
```

Depois de abrir, siga [Instalar e jogar](GUIDE.md#instalar-e-jogar). Em caso de falha, guarde o primeiro erro do terminal.

### Contêineres com /tmp montado com noexec

<details>
<summary><strong>Configurar um contêiner Fedora com Steam Headless</strong></summary>

Se faltar o WebKitGTK no Steam Headless, execute o comando abaixo como root **dentro do contêiner Fedora**. Depois volte à área de trabalho com seu usuário habitual.

```sh
dnf --repo=fedora --repo=updates install -y webkit2gtk4.1 bsdtar
```

Na área de trabalho do contêiner, execute os comandos abaixo na pasta do download como usuário habitual. A pasta pessoal precisa estar em um sistema de arquivos que permita execução.

```sh
sha256sum -c MK8-online-0.9.0-linux-x86_64.AppImage.sha256 &&
chmod +x MK8-online-0.9.0-linux-x86_64.AppImage &&
mkdir -p -m 700 "$HOME/tmp" &&
TMPDIR="$HOME/tmp" APPIMAGE_EXTRACT_AND_RUN=1 ./MK8-online-0.9.0-linux-x86_64.AppImage
```

[Teste anterior em contêiner com a 0.6.3](https://github.com/PlugNChug/MK8-online/actions/runs/46038695417)

</details>

[Documentação do AppImage](https://docs.appimage.org/user-guide/run-appimages.html) · [Fonte Linux 0.9.0](https://github.com/Vnnc1/MK8-online/tree/v0.9.0) · [Porte para Linux de mitch030504](https://github.com/Vnnc1/MK8-online/pull/83)

[appimage]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.0/MK8-online-0.9.0-linux-x86_64.AppImage
[checksum]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.0/MK8-online-0.9.0-linux-x86_64.AppImage.sha256
[tar]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.0/MK8-online-0.9.0-linux-x86_64.tar.gz
[tarsum]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.0/MK8-online-0.9.0-linux-x86_64.tar.gz.sha256
