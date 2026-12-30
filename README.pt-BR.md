<div align="center">

<img src="docs/tag-ratone-tend.png" alt="RatOne" width="160">

# MK8-online

[English](README.md) · **Português (Brasil)** · [Español](README.es.md)

</div>

Jogue **Mario Kart 8 Deluxe** nativamente no Windows ou no Linux. O launcher usa recompilação estática para gerar um executável para PC a partir da sua cópia do jogo. Dá para jogar sozinho, em tela dividida ou online.

> **Use sua própria cópia com a atualização 4.0.1.** O projeto não inclui arquivos do jogo, chaves do console, saves nem código recompilado do jogo.

## Download

**[Versão 0.9.3][release]** · [Notas da versão](docs/releases/0.9.3.md) · [Todas as versões](https://github.com/Vnnc1/MK8-online/releases)

| Sistema | Escolha o pacote |
| --- | --- |
| Windows x64 | [Instalador][setup] · [ZIP portátil][portable] |
| Linux amd64 | [AppImage][appimage] · [tar.gz][tar] |

No **Windows**, execute o instalador. Para usar o modo portátil, extraia o ZIP em uma pasta com permissão de gravação e abra `Launcher.exe`. Mantenha o arquivo `portable.txt` na mesma pasta.

No **Linux**, siga o [guia de instalação](docs/pt-BR/LINUX.md) ou as [instruções para o Steam Deck](docs/pt-BR/LINUX.md#steam-deck-ubuntu-via-distrobox). O suporte ao Linux é experimental na versão 0.9.3.

**É a primeira vez que você joga?** Vá para [Primeiros passos](#primeiros-passos) ou consulte o [guia de uso](docs/pt-BR/GUIDE.md).

## Como atualizar

Mantenha a pasta de dados para preservar seus saves e configurações. [Como fazer backup da instalação](docs/pt-BR/GUIDE.md#atualização-modo-portátil-e-desinstalação)

| Como você instalou o MK8-online | Como atualizar |
| --- | --- |
| Instalador do Windows, pacote do Linux ou versão portátil do Windows a partir da 0.9.0 | Clique em **Atualização disponível** ou abra **Suporte → Verificar atualizações**. Selecione **Atualizar agora** e aguarde o launcher reiniciar. |
| Versão portátil do Windows até a 0.8.1 | Escolha **Suporte → Baixar ZIP portátil**. Feche o jogo e o launcher e substitua apenas o `Launcher.exe`. Mantenha o arquivo `portable.txt` e a pasta `portable/`. |
| [RecompLauncher](https://github.com/elripalda/RecompLauncher#readme) | Atualize o MK8-online por lá. Aguarde o fim da verificação da versão. |

Se o launcher pedir, escolha **Instalar → Atualizar a build** antes de jogar. O launcher reaproveita arquivos compatíveis, mas a atualização da 0.8.1 pode exigir uma compilação completa. Mantenha `imports/mk8-4.0.1/extracted` e `dlc` na pasta de dados. Guarde uma cópia dos arquivos originais e das chaves em outro local.

Se houver várias pastas em `game-data`, deixe o launcher verificar as duplicatas após uma atualização bem-sucedida. Com links físicos, essas pastas podem parecer maiores que o espaço que ocupam no disco.

## Recursos

- No menu principal, abra os ajustes com **F1** no teclado ou **Home/Guide** no controle.
- Crie um Mii, importe um save ou adicione o Booster Course Pass.
- Jogue online pelo Infinity, pelo Rustendo ou com amigos na Steam.
- Use o modo ultrawide de até 32:9 com um piloto local nas corridas compatíveis, inclusive no VS mundial. A geração de quadros pode elevar a taxa de exibição a 120 FPS.
- Use o [launcher com um controle](docs/pt-BR/GUIDE.md#o-launcher-com-um-controle).
- Atribua os controles no jogo. Use teclado e mouse, Joy-Cons juntos ou separados, Switch Pro, DualSense, controles Xbox, Steam Controller ou outros controles USB compatíveis. No Windows, também é possível parear o Wii U Pro Controller e o Wii Remote Plus.
- Alterne entre a primeira e a terceira pessoa para cada jogador.
- Na versão de desenvolvimento, as [salas privadas do CTGP](docs/pt-BR/GUIDE.md#salas-privadas-do-ctgp) permitem votar nas 64 pistas do CTGP Deluxe, nas 48 originais e nas pistas opcionais do Booster Course Pass. Jogadores no Windows e no Ubuntu concluíram corridas juntos pela rede local e por convite da Steam. Em um servidor local do Rustendo, três jogadores no mesmo PC com Windows concluíram uma corrida pelo menu **Amigos**. As salas do CTGP no Rustendo conferem o pacote e a opção de DLC na entrada, fecham quando sai o resultado da votação e reabrem para a próxima votação. Faltam os testes no serviço público do Rustendo. Desative o CTGP para usar o Infinity. O pareamento público mantém a lista original de pistas.
- Explore o GameBanana e instale mods de RomFS. Escolha **Usar como → Variante** para pilotos e peças compatíveis. A opção original continua disponível, como na escolha da cor do Yoshi.

## Primeiros passos

### Requisitos

- Placa de vídeo e driver compatíveis com **Vulkan 1.3 ou superior**. No Windows, também é preciso ter o WebView2.
- Cerca de **28 GiB livres**, além do espaço para ferramentas e cache.
- Acesso à internet para os downloads iniciais.

### Compilar o jogo

1. Abra **Instalar → Arquivos do jogo**. Em **Pacotes do jogo**, selecione o jogo base e a **atualização 4.0.1** em formato NSP ou NSZ, além do arquivo `prod.keys` do seu console. Se você já extraiu o jogo com a atualização aplicada, escolha [Pasta já extraída](docs/pt-BR/GUIDE.md#instalar-e-jogar).
2. Escolha **Preparar jogo**. O launcher baixa as ferramentas e compila o jogo no seu PC. A primeira compilação pode demorar. Se a preparação parar, **Tentar de novo** reaproveita as etapas concluídas.

### Iniciar a primeira corrida

1. Em **Perfil Mii**, [crie um Mii ou importe um arquivo `.charinfo`](docs/pt-BR/GUIDE.md#mii). Aguarde a preparação do perfil.
2. Para jogar sem uma conta na versão 0.9.3, abra **Jogar**, clique na seta ao lado de **Iniciar jogo** e escolha **Iniciar offline**.

> **Versão em desenvolvimento** — Escolha **Jogar → Iniciar jogo**. Dá para correr localmente ou [conectar pelo jogo](docs/pt-BR/GUIDE.md#conexão-durante-o-jogo) sem reiniciar.

## Jogar com amigos

- **Tela dividida** — Escolha **Multijogador** no jogo e [atribua os controles](docs/pt-BR/GUIDE.md#controles) quando solicitado. Para 5 a 8 jogadores, primeiro ative [Tela dividida local para 5–8 jogadores](docs/pt-BR/GUIDE.md#tela-dividida) em **Configurações → Configurações do jogo → Experimental**, salve e reinicie o jogo.
- **Online na versão 0.9.0** — Em **Jogar**, escolha [Infinity](docs/pt-BR/GUIDE.md#conta-infinity) ou [Rustendo](docs/pt-BR/GUIDE.md#conta-rustendo) (experimental) e clique em **Iniciar jogo**. Entre na sua conta se o launcher pedir. No jogo, escolha **Jogar on-line**. Você também pode configurar a conta na aba **Online** do launcher.
- **Steam ou LAN** — Abra **Online → Steam** para convidar amigos. O [guia de salas](docs/pt-BR/GUIDE.md#salas-steam-com-amigos) explica como acessar o modo LAN no jogo.

## Personalize o jogo

| Quero… | Onde encontrar |
| --- | --- |
| [Importar um save](docs/pt-BR/GUIDE.md#importar-saves) | Jogar → Saves → Importar save |
| [Ajustar os gráficos](docs/pt-BR/GUIDE.md#gráficos), o áudio ou os controles | [F1 → Ajustes](docs/pt-BR/GUIDE.md#menu-do-jogo-e-configurações) no jogo |
| Escolher o tamanho inicial da janela | Configurações → Configurações do jogo → Imagem → Tamanho da janela |
| Mudar o idioma do jogo | Jogar → Idioma |
| Adicionar o [Booster Course Pass](docs/pt-BR/GUIDE.md#dlc-booster-course-pass), o [CTGP Deluxe](docs/pt-BR/GUIDE.md#pacote-de-pistas-ctgp-deluxe) ou [mods](docs/pt-BR/GUIDE.md#mods-de-romfs) | Jogar → Conteúdo adicional |
| Adicionar [pistas e arenas extras](docs/pt-BR/GUIDE.md#pistas-e-arenas-extras) na versão de desenvolvimento | Jogar → Conteúdo adicional → Mods RomFS → Pistas extras |
| Alterar o [Discord Rich Presence](docs/pt-BR/GUIDE.md#discord-rich-presence) (ativo por padrão) | Configurações → Configurações do launcher |

<details>
<summary><strong>O que mudou na 0.9.3?</strong></summary>

- A resolução **Dinâmica** acompanha o tempo que a GPU gasta em cada quadro, então a imagem fica mais nítida em GPUs integradas. O FSR 1 pesa menos nelas.
- No Windows, o jogo contorna uma falha dos drivers de vídeo da Intel anteriores ao 31.0.101.2145 que o fechava na primeira cena 3D.
- Você pode usar o launcher com um controle. No jogo, se você joga sozinho e o jogador 1 está no teclado, basta pressionar um botão do controle.
- A preparação do jogo não usa mais o componente que fechava em alguns PCs com o erro 3221226505. Ela aceita cópias de cartucho convertidas em NSP e diz qual pacote está errado.

</details>

## Precisa de ajuda?

Consulte o [guia do usuário](docs/pt-BR/GUIDE.md) e a [solução de problemas](docs/pt-BR/GUIDE.md#solução-de-problemas) ou entre no [Discord](https://discord.gg/Ge6uuhhd7s). O projeto está em teste público. Entre os [problemas conhecidos](docs/pt-BR/STATUS.md#pendências) estão os engasgos no primeiro uso de shaders e o aumento do consumo de memória de vídeo entre pistas.

**Se o jogo travar, deixe a janela aberta.** No launcher, escolha **Suporte → Gerar relatório**. Confira se o ZIP contém dados pessoais ou capturas de tela que você prefere manter em sigilo. [Abra uma issue](https://github.com/Vnnc1/MK8-online/issues/new) com os passos para reproduzir a falha e anexe o relatório revisado. [Como registrar um problema recorrente com F10](docs/pt-BR/GUIDE.md#relatar-um-problema)

Para investigar engasgos no Windows, escolha **Suporte → Modo de depuração → Desempenho**. Informe a pista e se a pausa ocorreu durante o carregamento ou na corrida.

## Como contribuir

[Compilar o projeto ou enviar uma alteração](docs/pt-BR/CONTRIBUTING.md) · [Roteiro](docs/pt-BR/ROADMAP.md) · [Apoiar o projeto no Ko-fi](https://ko-fi.com/vnnic)

## Créditos e licença

[**RatOne**](https://github.com/Vnnc1) criou e mantém o MK8-online. A base do projeto vem do SMM2Recomp (GPLv3) e do LASRecomp (MIT). O editor de Mii usa o [FFL.js](https://github.com/ariankordi/FFL.js) (AGPL-3.0). O instalador do Windows inclui o FFmpeg (LGPL 2.1). O código-fonte do FFmpeg acompanha cada versão.

A [GPL-3.0-or-later](LICENSE) cobre o código do projeto. Os colaboradores mantêm o crédito e os direitos sobre suas contribuições. Os [componentes de terceiros](docs/pt-BR/THIRD_PARTY.md) mantêm suas [próprias licenças](docs/licenses).

O projeto é independente, sem afiliação nem endosso da Nintendo ou da Valve. A licença não concede direitos sobre o código, os recursos ou as marcas da Nintendo. Mario Kart e outros nomes pertencem aos respectivos titulares.

[release]: https://github.com/Vnnc1/MK8-online/releases/tag/v0.9.3
[setup]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.3/MK8-online-0.9.3-setup.exe
[portable]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.3/MK8-online-0.9.3-windows-x64-portable.zip
[appimage]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.3/MK8-online-0.9.3-linux-x86_64.AppImage
[tar]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.3/MK8-online-0.9.3-linux-x86_64.tar.gz
