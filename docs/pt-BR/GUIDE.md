# Guia do usuário

[Início](../../README.pt-BR.md) · [English](../en/GUIDE.md) · **Português (Brasil)** · [Español](../es/GUIDE.md)

**Versão em desenvolvimento · Mario Kart 8 Deluxe 4.0.1** · [Download](../../README.pt-BR.md#download) · [Linux e Steam Deck](LINUX.md)

> **Baixou a [versão 0.9.3](../releases/0.9.3.md)?** Para jogar localmente, use a seta ao lado de **Iniciar jogo** e escolha **Iniciar offline**. Para jogar online, escolha Infinity ou Rustendo em **Jogar** e selecione **Iniciar jogo**. A conexão durante o jogo requer a versão em desenvolvimento e a atualização da build.

- **Primeira corrida** — [Requisitos](#requisitos) · [Instalar e jogar](#instalar-e-jogar) · [Mii](#mii) · [Controles](#controles)
- **Jogar com amigos** — [Tela dividida](#tela-dividida) · [Conectar no jogo](#conexão-durante-o-jogo) · [Serviços online](#qual-servidor-usar) · [Steam e LAN](#salas-steam-com-amigos)
- **Personalizar** — [DLC](#dlc-booster-course-pass) · [CTGP](#pacote-de-pistas-ctgp-deluxe) · [Pistas extras](#pistas-e-arenas-extras) · [Mods](#mods-de-romfs) · [Variantes](#variantes-cosméticas-nativas) · [Fontes](#fontes-do-console)
- **Configurar** — [Gráficos](#gráficos) · [F1 e áudio](#menu-do-jogo-e-configurações) · [Atividade no Discord](#discord-rich-presence)
- **Arquivos** — [Atualizar, fazer backup ou desinstalar](#atualização-modo-portátil-e-desinstalação) · [Importar ou restaurar um save](#importar-saves)
- **Ajuda** — [Solução de problemas](#solução-de-problemas) · [Travamentos e falhas](#relatar-um-problema) · [Problemas conhecidos](STATUS.md#pendências)

## Requisitos

- **Windows x64** com WebView2. O launcher instala sozinho um **Python 3.12 x64** privado.
- **Linux amd64 (experimental)** com as bibliotecas do [guia de Linux](LINUX.md). Se necessário, o launcher baixa uma cópia privada do Python 3.12.
- GPU e driver com **Vulkan 1.3 ou mais novo**. Não há especificação mínima geral de CPU/GPU qualificada.
- Seu próprio jogo base, a **atualização 4.0.1** e o `prod.keys` do seu console, ou uma pasta do jogo já extraída e suportada.
- Cerca de **28 GiB livres** para extração e preparação (incluindo 4 GiB de reserva de segurança), além de espaço para ferramentas e caches. SSD recomendado.
- Internet para baixar as ferramentas e bibliotecas na primeira instalação e para atualizar o launcher.

## Instalar e jogar

1. No Windows, execute o instalador. Para usar o ZIP portátil, extraia o conteúdo em uma pasta gravável e abra o `Launcher.exe` com o `portable.txt` ao lado. No Linux, [abra o pacote do seu sistema](LINUX.md#instalação).
2. Abra **Instalar → Arquivos do jogo** e escolha a opção que corresponde aos seus arquivos.
   - **Pacotes do jogo** — Selecione o jogo base e a atualização 4.0.1 em NSP ou NSZ. Se o launcher não encontrar o `prod.keys` na mesma pasta, selecione o arquivo do seu console. Você também pode selecionar o pacote do Booster Course Pass.
   - **Pasta já extraída** — Escolha a pasta que contém `exefs`, `romfs` e `control.nacp` (ou `control/control.nacp`). Confira se o launcher detectou a versão **4.0.1**. A atualização precisa estar aplicada.
3. Escolha **Preparar jogo**. O launcher baixa as ferramentas e compila o jogo no seu PC. Se a preparação parar, **Tentar de novo** reaproveita as etapas concluídas.
4. [Crie ou importe um Mii](#mii) e aguarde o fim da preparação. Para ocultar sua atividade, [desative o Discord Rich Presence](#discord-rich-presence) antes de iniciar o jogo.
5. Selecione **Jogar → Iniciar jogo**. Na tela de título, pressione um botão do controle ou **K** no teclado. Para uma corrida local, você não precisa de conta. Se já tiver entrado em uma sala, o jogo usará essa sala.

**Importou o Booster Course Pass?** Novas importações ativam o pacote após a verificação. Confira em **Jogar → Conteúdo adicional → Booster Course Pass**. Se o interruptor estiver indisponível, escolha **Ver log**. [Ajuda com o DLC](#dlc-booster-course-pass)

<details>
<summary><strong>Idioma, verificação de arquivos e logs das ferramentas</strong></summary>

**Parar jogo** solicita o encerramento normal. Na próxima vez, o launcher abre na aba **Jogar** se a compilação estiver em dia.

**Idioma:** o launcher e o instalador oferecem English, Português (Brasil) e Español (**Language / Idioma**). O idioma do jogo é escolhido à parte, em **Jogar → Idioma**.

No Windows, **Auto** segue o idioma de exibição do Windows. Se o jogo não oferecer esse idioma, usa o inglês. Para escolher outro, selecione o idioma e reinicie o jogo.

Use a atualização 4.0.1. Uma cópia de cartucho convertida para NSP é aceita quando cada arquivo extraído confere com o 4.0.1. O launcher não importa arquivos XCI ou XCZ diretamente, e outras versões do jogo ainda não foram validadas. Uma cópia extraída pode usar as fontes do sistema.

Em **Instalar → Preparar jogo → Ferramentas**, é possível acompanhar o progresso, consultar os logs e instalar as ferramentas separadamente. No Windows, o CPython vem do pacote oficial do NuGet na versão definida pelo projeto. O launcher verifica os hashes do pacote e das dependências e tenta outra fonte no Windows se o download da versão fixada do Zig falhar. Mantenha o antivírus ativo.

</details>

## Mii

1. Abra **Perfil Mii**. Aguarde o primeiro download ou expanda **Usar um arquivo local** para selecionar a sua biblioteca Mii.
2. Digite um nome de 1 a 10 caracteres, escolha **Criar Mii** e personalize o Mii. Se já tiver um perfil, escolha **Importar Mii do Switch (.charinfo)**.
3. Após editar, escolha **Salvar Mii**. O launcher prepara os modelos do jogo. Aguarde a liberação de **Jogar**.

Selecione o Mii ativo no topo da página. Para levá-lo a outro PC, salve as alterações e escolha **Exportar .charinfo**.

**Os rostos não aparecem no jogo?** Feche o jogo e abra **Perfil Mii** de novo para que o launcher prepare os modelos que faltam. Aguarde o fim da preparação antes de jogar. O editor pode mostrar o rosto mesmo quando faltam os modelos do jogo.

<details>
<summary><strong>Biblioteca Mii, prévia 3D e amiibo</strong></summary>

No primeiro uso, o launcher verifica e guarda `AFLResHigh_2_3.dat` de uma cópia da biblioteca do Miitomo no Internet Archive.

Se a prévia 3D estiver indisponível, você ainda pode editar e salvar usando as opções numeradas. No Linux, se a página do WebKit travar, o launcher a recarrega uma vez com o WebGL desligado até o fim da sessão. Você pode perder edições não salvas.

Para ler seus arquivos amiibo `.bin`, abra a tela **amiibo** do jogo e escolha **Ler amiibo (F2)**. Você pode selecionar um arquivo ou uma pasta. Os trajes desbloqueados nessa tela ficam no save do jogo.

</details>

## Discord Rich Presence

O launcher vem com **Discord Rich Presence** ativado. Se o aplicativo do Discord estiver aberto e permitir o compartilhamento de atividades, seus contatos poderão ver o tempo de jogo, o menu ou a sala, a pista, o modo e a contagem de jogadores. Mesmo uma corrida local pode aparecer no Discord.

Para ocultar a atividade, desative **Configurações → Configurações do launcher → Discord Rich Presence** antes de iniciar o jogo. A alteração vale na próxima partida iniciada pelo launcher. Se a opção estiver indisponível, confira se `MK8_DISCORD_APP_ID` tem valor inválido ou igual a `0`.

## Controles

Na tela de título, pressione um botão no controle do jogador 1 ou **K** para usar o teclado. Um clique do mouse mantém o controle atual. Volte à tela de título para trocar de controle. Se o jogador 1 estiver no teclado e você jogar sozinho, pressione um botão do controle em um menu ou durante a corrida para usá-lo. O teclado continua funcionando.

**Teclas padrão**

- **K / J** — A / B (confirmar ou acelerar / voltar ou frear)
- **W A S D** — analógico esquerdo. Use **A / D** para virar.
- **Q / E** — L / R (usar item / pular ou derrapar)
- **Enter** — + (pausar)
- **F1** — ajustes. Durante uma corrida multijogador local, abre o menu de pausa normal.

Para trocar um comando, abra **Configurações → Configurações do jogo → Controles** no launcher. Selecione a ação e pressione a nova tecla ou botão. **Esc** cancela. Escolha **Usar Tab** para atribuir Tab. Salve antes de iniciar o jogo novamente.

### O launcher com um controle

Navegue com o direcional ou o analógico esquerdo. **A** seleciona ou ajusta, **B** volta, **LB/RB** trocam de aba e **LT/RT** trocam de subaba. A barra na parte de baixo mostra os botões do último controle usado. No PlayStation, **×** seleciona e **○** volta. No Switch, **B** seleciona e **A** volta.

Para escolher os botões mostrados na barra, ou para desativar a navegação e ocultar a barra, abra **Configurações → Configurações do launcher**.

### Tela dividida

1. Para cinco a oito jogadores, ative **Configurações → Configurações do jogo → Experimental → Tela dividida local para 5–8 jogadores**, salve e reinicie o jogo. Para dois a quatro, deixe a opção desligada.
2. Escolha **Multijogador** e o número de jogadores. Antes de selecionar os personagens, entre com **L + R** no controle, **SL + SR** em um Joy-Con ou **Enter** no teclado disponível. Só um jogador pode usar o teclado diretamente.
3. O jogador 1 confirma com **OK**. Com cinco a oito jogadores, os demais entram de novo em ordem na primeira visita após a tela de título.

<details>
<summary><strong>Combinar ou separar Joy-Cons e trocar controles</strong></summary>

Pressione **SL** ou **SR** para usar um Joy-Con na horizontal. Com um esquerdo e um direito, um botão frontal seleciona o par. Se houver vários, segure **L** no esquerdo e **R** no direito desejado e solte os dois.

**Reatribuir controles.** Na seleção de personagens com dois a oito jogadores locais, pressione **+** no controle do jogador 1 ou a tecla configurada para Start. Com dois a quatro jogadores, também é possível clicar em **−/+**. Selecione uma linha para atribuir um controle livre ou trocar dois jogadores e escolha **Aplicar**.

**Separar um par de Joy-Con:** no menu de controles, selecione o jogador que vai receber uma metade e segure **SL + SR** nesse Joy-Con. **Aplicar** separa o par e **Cancelar** mantém os controles juntos. Cada metade passa a controlar o próprio jogador. Pro Controller e teclado podem ser combinados com Joy-Con em qualquer ordem.

**Keyboard Splitter no Windows:** o MK8-online tem uma vaga para o teclado nativo. Se uma tecla mover dois jogadores, abra o menu de controles na seleção de personagens e escolha **Limpar tudo**. Pressione os botões mapeados como **L + R** em cada um dos dois controles virtuais, na ordem dos jogadores, e escolha **Aplicar**. Isso remove a atribuição do teclado nativo e deixa apenas os controles virtuais enviarem comandos para esses jogadores.

</details>

<details>
<summary><strong>Controles do Wii, Steam Input e reconexão</strong></summary>

**Controles do Wii no Windows.** Pressione o botão vermelho **SYNC** do controle e escolha **Configurações → Configurações do launcher → Parear controle**. A vibração fica desativada no Wii Remote e no Wii U Pro Controller. Solte os botões que estavam pressionados durante a reconexão antes de usá-los de novo. Segure o [Wii Remote Plus](log/controllers.md#wii-remote-plus) na horizontal, com o direcional à esquerda. Pressione **2** para confirmar e **1** para voltar.

Controles compatíveis com a SDL, teclado e controles do Switch são suportados. A Entrada Steam pode ficar ativada para o Spacewar no solo ou numa sala Steam; um controle virtual inativo da Steam deixa a vaga livre para o controle físico detectado pelo GameInput do Windows.

**Desconexões:** numa corrida local em tela dividida, quem desconecta fica sem comandos e os demais continuam. Um controle identificável volta à mesma vaga ao reconectar.

Durante uma corrida solo, se o único controle atribuído for desconectado, você pode reconectá-lo sem fio ou conectar outro controle para assumir o Jogador 1. Isso também funciona quando USB e Bluetooth identificam o controle como dispositivos diferentes. As atribuições explícitas de jogadores e os pares de Joy-Cons mantêm suas vagas.

</details>

<details>
<summary><strong>Calibração dos analógicos e teste de controle</strong></summary>

Em **Controles → Zona morta dos analógicos**, escolha de 0 a 50% para ignorar movimentos pequenos perto do centro dos dois analógicos. O ajuste vale para todos os controles e o padrão é 10%. A opção fica no launcher e no menu F1 durante o jogo.

Em **Controles → Calibrar analógicos**, solte os dois analógicos do primeiro controle e selecione **Iniciar**. Um par de Joy-Con conta como um controle. Após meio segundo, o jogo mede o maior desvio radial por dois segundos e sugere um ponto percentual acima do valor arredondado para cima. Selecione **Aplicar** para mudar a zona morta de todos os controles. Se o valor ultrapassar 50% ou faltarem amostras, repita a medição.

**Controles → Teste de controle** mostra botões, gatilhos e analógicos do primeiro controle SDL. Os comandos continuam navegando no menu. **Interface → Reduzir animações** desativa os deslizes de página e os pulsos de seleção do F1.

</details>

<details>
<summary><strong>Vibração e configuração do DualSense por USB</strong></summary>

A **vibração HD** funciona no Pro Controller original do Switch, nos Joy-Con individuais e em um par identificável de Joy-Con oficiais via Bluetooth. No Windows, há também um modo opcional para o DualSense via USB. Os demais controles usam a vibração padrão da SDL.

A zona morta dos analógicos começa em 10%. A **intensidade da vibração** começa em 25% para a vibração padrão e os controles Nintendo e em 50% para o DualSense com vibração HD via USB. Se você já escolheu uma intensidade, ela vale para todos os jogadores, mesmo ao trocar de modo. Selecione 0% para desativar a vibração de todos os controles. As opções anteriores ligado e desligado passam a 100% e 0%.

**Vibração HD do DualSense via USB (Windows)**

A vibração HD do DualSense vem desligada. O launcher só baixa a biblioteca depois que você ativa a opção.

1. Conecte o DualSense com um cabo USB de dados. Mantenha o dispositivo de reprodução do controle habilitado no Windows. Continue usando os alto-falantes ou fones habituais para o som do jogo.
2. Em **Configurações → Configurações do jogo → Controles**, ative **Vibração HD do DualSense (USB)**, salve e inicie o jogo. Se ativar a opção em **F1 → Ajustes → Controles** durante a partida e aparecer **Pendente**, feche o menu para salvar. Escolha **F1 → Sair → Voltar ao launcher** e abra o jogo novamente. **Reiniciar jogo** mantém o mesmo processo e a instalação continua pendente.
3. Na primeira abertura com a opção ligada, o launcher baixa o [RenHDrum 0.8.0](THIRD_PARTY.md) do GitHub (cerca de 1 MB) e confere o tamanho e o SHA-256. A cópia verificada funciona sem internet e continua disponível após atualizar a build do jogo. O launcher pode permanecer aberto.

Nos estados **Pendente** e **Falha na instalação**, a vibração padrão continua com a intensidade inicial de 25%. **Ligado** indica que o launcher verificou o RenHDrum para esta sessão. A intensidade inicial da vibração HD do DualSense via USB passa a 50%. Um valor salvo, inclusive 0%, sempre tem prioridade. Se a instalação falhar, mantenha a opção selecionada, saia do jogo e abra-o novamente pelo launcher com acesso à internet. Depois que a biblioteca carregar, desligue e ligue a vibração HD no F1 para comparar os modos na mesma sessão. Desligar a opção mantém a cópia local.

Se sentir apenas a vibração padrão, confira se o cabo transmite dados, se o Windows reconhece o dispositivo de áudio de quatro canais a 48 kHz do controle e se o Steam Input ou outro remapeador está ocultando o controle físico. Confira a **intensidade da vibração** e procure `[RenHDrum] DualSense USB ready` em `game.log`. Se a opção estiver indisponível no launcher, atualize a build do jogo para Windows. Via Bluetooth, o DualSense usa a vibração padrão. O modo HD atua apenas nos motores das empunhaduras e mantém o alto-falante e os gatilhos adaptáveis inalterados.

</details>

<details>
<summary><strong>Direção por movimento e sensores externos</strong></summary>

**Direção por movimento:** conecte um controle que forneça giroscópio e acelerômetro à SDL. No menu de pausa da corrida, pressione **Y** para ativar os **controles por movimento** e segure o controle como um volante.

Para usar um controle XInput com um servidor Cemuhook/DSU local, mantenha o mapeamento dos botões. Feche o launcher, defina `MK8_DSU=1:0` no ambiente dele e abra-o novamente. Isso associa o jogador 1 à vaga 0 do servidor em `127.0.0.1:26760`. O formato é `jogador:vaga[:porta]`, com um jogador de 1 a 4 e uma vaga de 0 a 3. Ative os **controles por movimento** conforme indicado acima. Os sensores nativos da SDL e o movimento da Steam têm prioridade. Remova a variável e reinicie para desativar o DSU.

No Windows, o jogo pode ler os sensores de movimento de um Switch Pro Controller via Bluetooth enquanto a Entrada Steam cuida dos botões e analógicos. O leitor de movimento inicia automaticamente. Se o controle desconectar, reconecte-o por Bluetooth para retomar a direção. Se os controles por movimento estiverem indisponíveis na sua configuração, selecione **Desativar Entrada Steam** em **Propriedades → Controle** do jogo na Steam e reinicie para usar o controle nativo. [Relato sobre a Entrada Steam #164](https://github.com/Vnnc1/MK8-online/issues/164)

</details>

## Conexão durante o jogo

1. Selecione **Jogar on-line** para um ou dois jogadores ou escolha os fantasmas online no Contra-relógio. Abrir o Contra-relógio para jogar sozinho mantém o jogo offline.
2. Se ainda não definiu um serviço padrão e só uma conta está conectada, o jogo usa essa conta. Para definir a preferência antes de jogar, abra **Online**, escolha [Infinity](#conta-infinity) ou [Rustendo](#conta-rustendo) e selecione **Usar por padrão**. Se as duas contas estiverem conectadas e não houver um padrão, o launcher pedirá que você escolha.
3. Aguarde a conexão no jogo. Se aparecer **Continue no launcher**, faça login se necessário e selecione **Conectar ao Infinity** ou **Conectar ao Rustendo**. O jogo continua sem reiniciar. Para desistir, pressione **B** durante a espera ou escolha **Cancelar** no launcher.

Volte ao menu principal do jogo para se desconectar. Você pode continuar jogando localmente, trocar de conta ou sair dela. Enquanto você joga no Infinity, outras janelas do launcher não podem alterar essa conta. Se fechar a janela do launcher nesse modo, ela será minimizada para que o launcher possa cuidar do login e manter a conexão.

## Qual servidor usar

- **No mesmo PC** — [Configure a tela dividida](#tela-dividida). Não é preciso ter conta online.
- **Mundial** — Escolha **Jogar on-line** no jogo. Para preparar a conta com antecedência, abra **Online** no launcher e escolha [Infinity](#conta-infinity) ou [Rustendo](#conta-rustendo).
- **Com amigos da Steam** — [Crie uma sala ou entre em uma](#salas-steam-com-amigos) pelo launcher. O jogo usa [LAN Play](#lan-play) para essas salas.

Desative os pacotes de **Pistas extras** antes de conectar, inclusive os que só acrescentam arenas de batalha. Na versão 0.9.3, desative também o CTGP Deluxe. A versão de desenvolvimento permite testar o [CTGP com amigos](#salas-privadas-do-ctgp).

Ao abrir **Online**, o launcher mede quanto tempo o Infinity em São Paulo e o Rustendo em Falkenstein levam para responder e recomenda o serviço mais rápido. A distância até o servidor pesa mais na entrada em salas. Durante a corrida, a distância entre os jogadores importa mais.

A medição abre uma conexão com cada servidor sem enviar dados da conta. Os resultados valem por 30 minutos. Jogar apenas localmente não dispara essa medição.

## Conta Infinity

O login adiciona você ao servidor do Infinity no Discord. Para jogar, é preciso continuar nesse servidor, aceitar as regras e ter uma conta do Discord criada há pelo menos sete dias.

1. Abra **Online → Infinity → Entrar com o Discord**. Confira se o código no navegador é o mesmo do launcher. Se nenhum navegador abrir, escolha **Copiar link** e cole o endereço em um deles.
2. Aceite as regras e escolha um gamertag se necessário.
3. Se o jogo estiver aguardando, escolha **Conectar ao Infinity**. Caso contrário, selecione **Jogar on-line** no jogo.

Se você ainda não escolheu um servidor, o launcher seleciona um servidor oficial com vaga. Para trocar, selecione **Usar este servidor**. Se o servidor estiver cheio quando o jogo solicitar a conexão, você entra na fila. Em **Online → Infinity**, você pode consultar a posição e cancelar a entrada.

<details>
<summary><strong>Trocar de servidor, ver salas e sair da conta</strong></summary>

Os servidores oficiais aparecem primeiro. Abra **Servidores da comunidade** para ver outras opções. O launcher guarda sua escolha de servidor até você entrar com o Discord de novo.

Em uma sessão do Infinity, escolha **F1 → Online → Abrir Infinity** para ver quantas pessoas estão no servidor, as salas abertas a todos com a pista em jogo, a sua sala com o ID dela e os seus amigos. Uma sala de amigos só aparece para quem está nela. Para entrar em uma corrida ou na partida de um amigo, use o **Jogar on-line** do jogo. Um servidor anterior ao DeluxeKartMP 0.3.0 não lista as salas ali.

Os jogos do Infinity neste computador compartilham a conta. Sair da conta afeta todos eles. O launcher guarda a conta criptografada para o usuário do Windows ou em um arquivo restrito ao seu usuário no Linux.

</details>

## Conta Rustendo

O Rustendo é o nosso próprio servidor online, ainda **experimental**. Pode haver falhas e desconexões. O servidor fica em Falkenstein, Alemanha. Você precisa de uma conta em [rustendo.network](https://rustendo.network) com o e-mail confirmado.

1. Abra **Online → Rustendo** e escolha **Entrar no Rustendo**. O login abre no navegador; se você o fechou, escolha **Abrir o navegador de novo**. Se nenhum navegador abrir, escolha **Copiar link** e cole o endereço em um deles.
2. Se o jogo estiver aguardando, escolha **Conectar ao Rustendo**. Caso contrário, volte ao jogo e selecione **Jogar on-line**.

Em uma sessão do Rustendo, **F1 → Online** mostra seu nome de jogador. Escolha **Abrir Rustendo** para ver seus amigos. O Rustendo não lista salas nesse menu.

Seus amigos do Rustendo aparecem no jogo, mas entrar na sala de um amigo pela lista de amigos ainda não funciona. **Sair do Rustendo** esquece a conta neste computador. Ela fica criptografada para o seu usuário do Windows ou, no Linux, em um arquivo que só o seu usuário pode ler.

## Salas Steam com amigos

Para uma sala comum, use em cada PC a mesma versão do jogo (4.0.1) e configuração de DLC, com o CTGP e as pistas extras desativados, um Mii e uma conta conectada à Steam. Ative **Configurações → Configurações do launcher → Integração com a Steam**. A Steam exibe **Spacewar**, o aplicativo de teste dela. O launcher procura uma biblioteca compatível nos jogos instalados.

1. Como anfitrião, escolha **Online → Steam → Criar sala**, depois **Convidar** ao lado do amigo em **Amigos da Steam**, ou use **Convidar pela Steam**. O jogo do anfitrião abre e cria a sala LAN.
2. **Amigo:** aceite o convite no launcher (**Aceitar**), no chat da Steam ou com **Entrar** na sala do amigo e escolha **um ou dois jogadores locais**. O jogo abre a lista de salas LAN e entra; com dois jogadores, o segundo se registra e escolhe o Mii antes.
3. Todos escolhem personagem e kart; o anfitrião define as regras.

### LAN Play

Se a entrada automática parar, mantenha a sala da Steam conectada. No menu principal, segure **L + R** e pressione o **analógico esquerdo**. Selecione **LAN Play**. O anfitrião escolhe **Create Room** e os convidados selecionam a sala no **Lobby**. O atalho revela o menu. Ele não envia convites nem conecta redes separadas.

<details>
<summary><strong>Amigos ausentes, erros de biblioteca da Steam e Spacewar</strong></summary>

**Limites conhecidos.** Se o launcher do seu amigo estiver fechado, a Steam pode tentar abrir o Spacewar. Abra o launcher e escolha **Entrar**. O [teste da Steam entre dois PCs](log/ctgp-dlc.md#salas-privadas-do-ctgp) usou uma sala privada do CTGP na mesma rede doméstica. Ainda falta testar a reconexão após uma queda.

**Biblioteca da Steam.** O cliente da Steam por si só pode não incluir a biblioteca necessária. O launcher procura no caminho configurado, na pasta de dados, na pasta do executável e nos jogos instalados pela Steam até encontrar uma biblioteca compatível. Se nenhuma funcionar ou aparecer um erro de ausência de `SteamAPI_SteamFriends_v017`, defina `MK8_STEAM_DLL` com o caminho completo de uma biblioteca compatível de 64 bits de um jogo instalado de confiança. Use `steam_api64.dll` no Windows ou `libsteam_api.so` no Linux. Reabra o launcher.

Você pode jogar sem abrir o Spacewar. Desative **Configurações → Configurações do launcher → Integração com a Steam**. Se a Steam já estiver conectada, reinicie o launcher. Para usar as salas Steam, ative a integração de novo.

</details>

## DLC Booster Course Pass

**Já importou o pacote?** Confira **Jogar → Conteúdo adicional → Booster Course Pass**. Se você o importou na versão 0.9.0 e ele continua desativado, ative-o aqui. Desde a versão 0.9.1, a importação ou reinstalação ativa o pacote após a verificação. Atualizar sem selecionar um pacote mantém sua escolha. O campo de arquivo opcional pode ficar vazio mesmo com as pistas instaladas.

Para adicionar o pacote depois, selecione o NSP ou NSZ do Booster Course Pass v65536 e as chaves, se necessário. Escolha **Importar DLC NSP/NSZ…** e aguarde a verificação. Confira o resultado em **Ver log**. Se a verificação falhar, deixe a opção desligada para jogar o jogo base. Use **Reinstalar ou selecionar outro NSP/NSZ** para tentar de novo sem remover uma instalação válida.

## Pacote de pistas CTGP Deluxe

O CTGP Deluxe 1.1.1 foi feito para o MK8 3.0.3. O MK8-online adapta seus recursos de pistas ao 4.0.1 sem executar o plugin original. A compatibilidade é incompleta: persistem bugs por pista, defeitos gráficos e quedas de desempenho.

1. Baixe o CTGP Deluxe em [ctgpdx.com](https://www.ctgpdx.com/download) (uso pessoal) e extraia.
2. **Jogar → Conteúdo adicional → CTGP Deluxe**: escolha a pasta extraída (a que tem `atmosphere/`) e clique em **Importar CTGP…**. No mesmo disco da pasta de dados leva segundos e não ocupa espaço extra (hardlinks). Escolha onde ficam as pistas:
   - **Em 16 copas novas (padrão)** — as 64 pistas em mais duas páginas de copas (L/R), com nomes, imagens, músicas e ícones próprios.
   - **No lugar das copas do jogo base** — 48 pistas, +16 com o DLC.
   - **No lugar das copas do DLC** — 48 pistas ao lado das 48 originais; requer o Booster Course Pass.
3. Em **Jogar → Conteúdo adicional → CTGP Deluxe**, ligue o interruptor depois que o launcher verificar a importação. Uma nova importação começa desativada. Desligue o interruptor para jogar o jogo original. Com o CTGP ligado, o jogo usa saves próprios, criados uma vez como cópia dos seus.

**Iniciar offline** mantém a configuração do DLC e permite usar outros mods de RomFS. Os menus próprios e o botão aleatório do CTGP não estão disponíveis. Os fantasmas de staff são os da pista original. Os tempos das pistas modificadas ficam neste dispositivo. Desative o CTGP para usar fantasmas online. O MK8-online não distribui o CTGP.

### Salas privadas do CTGP

**Experimental, apenas na versão de desenvolvimento.** Todos precisam de um Mii, do jogo 4.0.1 e dos mesmos arquivos do CTGP Deluxe 1.1.1. Recompile o jogo se a biblioteca for anterior à votação de pistas de origens diferentes. Atualizar apenas o runtime mantém o código de votação antigo.

Em **Jogar → Conteúdo adicional**, desative as **Pistas extras**, importe o CTGP e ative-o. Escolha a mesma disposição em todos os PCs.

- **Em 16 copas novas** acrescenta as 64 pistas do CTGP na terceira e na quarta páginas. Com o Booster Course Pass ativado em todos os PCs, é possível votar em qualquer uma das 160 pistas. Com ele desativado em todos os PCs, são 112. Escolha a pista do CTGP diretamente. Na quarta página, use uma das quatro primeiras copas. As outras posições estão vazias e podem exibir um aviso antigo de DLC. A opção **Aleatória** sorteia uma das pistas do próprio jogo. Todos carregam a versão escolhida pelo jogador sorteado, mesmo quando duas pistas usam o mesmo número.
- **No lugar das copas do jogo base** mantém a opção original da sala privada com 48 pistas do CTGP. Desative o Booster Course Pass nessa disposição.

Abra **Online → Steam** nos dois PCs e escolha uma opção.

- **Convite pela Steam.** Entre na Steam e ative a integração. Deixe o launcher aberto nos dois PCs. O anfitrião escolhe **Criar sala** e convida os demais jogadores diretamente. Aceite o convite no launcher para iniciar o jogo. A sala não aparece na lista de amigos.
- **Mesma rede.** Abra **Jogar na rede local sem a Steam**. Selecione **Criar sala local** e envie o código em particular. Os convidados colam o código e escolhem **Entrar**. Depois da conexão, cada um escolhe **Jogar na sala**. Se o anfitrião não responder, confira se o firewall dele permite o launcher na rede local ou tente trocar de anfitrião.

O launcher confere o pacote inteiro ao conectar e novamente antes de abrir o jogo. Em discos mais lentos, isso pode levar alguns minutos. Espere todos entrarem na sala antes de iniciar a corrida.

Os demais mods de RomFS ficam desativados durante a sessão. O progresso fica no save do CTGP. As disposições que substituem as copas do DLC continuam offline.

**Amigos pelo Rustendo (experimental).** Atualize o launcher, prepare o jogo de novo e use **Em 16 copas novas** com os mesmos arquivos do CTGP e a mesma configuração de DLC em todos os PCs. Escolha **Iniciar jogo → Jogar on-line**, conecte-se ao Rustendo e abra **Amigos**.

1. O anfitrião cria a sala, aperta **−** ou **+** para ver o ID de cinco dígitos e o compartilha em particular.
2. Tenha o ID em mãos. Os demais jogadores escolhem a busca pelo ID da sala e digitam os cinco números, mesmo se o teclado pedir um nome. Apague o ID anterior antes de digitar outro. No servidor local do Rustendo, a busca funcionou com o botão de entrada desativado no cartão do amigo.
3. Entre antes do fim da votação. No Rustendo, o anfitrião fecha a sala assim que a pista é definida. Se a sala estiver fechada, tente entrar de novo com o mesmo ID quando o grupo voltar à seleção de pistas ou à sala de espera. Quem entrar como espectador depois da votação poderá ver a pista original.
4. Com dois ou mais pilotos, avance além da página do DLC para votar em uma pista do CTGP. Se o grupo ou os pacotes não coincidirem na votação, o jogo carrega a pista original. Confira a pista na tela de carregamento antes de contar o resultado.

**Verificação da sala no Rustendo.** O jogo define a senha automaticamente quando você cria uma sala com CTGP ativo. Os convidados só precisam digitar o ID de cinco dígitos. Se aparecer `2618-0545`, confira se todos prepararam o jogo de novo, ativaram o mesmo pacote do CTGP em 16 copas novas e escolheram a mesma opção de DLC. A senha verifica a compatibilidade. Compartilhe o ID da sala só com os convidados.

Nas corridas públicas, o jogo mantém as pistas originais. Os demais mods de RomFS ficam desativados nessa sessão. Com o CTGP ativo, só o Rustendo está disponível no modo online. Para usar o Infinity, desative o CTGP e reinicie o jogo. O serviço padrão continua o mesmo.

**Se alguém perder a conexão**, o kart ainda pode marcar pontos, mesmo sem o CTGP. Confira quem terminou a corrida antes de registrar a classificação de um campeonato. Se o anfitrião sair durante a prova, talvez seja preciso criar outra sala. Até testarmos o serviço público do Rustendo, prefira a LAN ou a Steam para corridas marcadas.

<details>
<summary><strong>Atualizar um pacote importado antes da 0.7.1</strong></summary>

Se você importou o pacote antes da 0.7.1, selecione a mesma pasta extraída do CTGP em **Importar novamente…** para atualizar as cores das copas, músicas, nomes localizados das pistas e rótulos dos consoles. Seu save do CTGP é preservado.

</details>

## Mods de RomFS

Feche o jogo e abra **Jogar → Conteúdo adicional → Mods RomFS**. Use mods de fontes confiáveis para a versão 4.0.1 que alterem os recursos do jogo. Patches de executáveis, trapaças e plugins não são compatíveis. Online, use apenas mudanças cosméticas.

1. **Obtenha o arquivo.** Em **Explorar GameBanana**, escolha a categoria, abra a página do mod, confira os requisitos e selecione **Baixar**. Se já tiver um ZIP, RAR ou 7Z, pule essa etapa.
2. **Instale o mod.** Escolha **Instalar de um arquivo**, selecione o arquivo e confirme o nome ou as pastas. O download sozinho não instala o mod. Novos mods começam desativados.
3. **Escolha como usar.** Para manter o piloto original, escolha [Usar como → Variante](#variantes-cosméticas-nativas). Para manter as pistas originais, escolha [Pistas extras](#pistas-e-arenas-extras). **Substituição** altera o recurso em todo o jogo nesse PC.
4. **Ative e jogue.** Ligue o mod e inicie o jogo. Para uma variante, selecione o piloto original ou pressione **X** no kart, pneu ou planador original. Use **L/R** para trocar a página de pilotos.

**A opção não apareceu?** Confira se o original está desbloqueado e se o mod está ativo. As variantes aceitam até quatro jogadores locais. Desative o modo de 5 a 8 jogadores e as substituições de menu incompatíveis. O CTGP sozinho desativa as variantes. A [prévia de pistas extras](#pistas-e-arenas-extras) permite combiná-las com o CTGP. Trajes Mii não são compatíveis.

<details>
<summary><strong>Categorias do GameBanana, downloads e instalação manual</strong></summary>

**Explorar GameBanana** abre o catálogo público de MK8 Deluxe em **Jogar → Conteúdo adicional → Mods RomFS**. Ao abrir o catálogo, o launcher consulta o GameBanana para obter a lista e as imagens. A pesquisa envia o título e os filtros. Os mods locais continuam disponíveis sem internet.

1. Escolha **Mods → Skins → Characters** e um piloto, **Courses** para pistas ou **Sons e música → Soundtrack** para músicas. As categorias vêm do GameBanana e mantêm os nomes originais. Em janelas estreitas, use o menu de categorias.
2. Pesquise na categoria atual, ordene os resultados ou mude de página. **Pesquisar por nome da pista** preenche a busca por título. Mods que omitem o nome ou usam outra grafia podem ficar de fora.
3. Abra a página do mod e confira os requisitos e as instruções do autor em **Ver no GameBanana**. Escolha **Baixar** ao lado do arquivo desejado. **Abrir downloads** mostra a pasta `gamebanana/` dentro da pasta de dados do launcher.

O launcher baixa arquivos ZIP, RAR e 7Z de até 4 GiB com as verificações do GameBanana concluídas e aprovadas. Confere o tamanho e a soma de verificação e mantém pelo menos 4 GiB livres. Essas verificações não garantem segurança nem compatibilidade. Prefira autores de confiança e confira se o mod funciona com RomFS na versão 4.0.1. O launcher reaproveita um arquivo idêntico. Se houver um arquivo diferente com o mesmo nome, mova-o antes de tentar novamente.

Use um único arquivo ZIP, RAR ou 7Z sem senha. Ele pode conter `romfs/` ou pastas como `Driver/`, `Audio/` ou `Model/` dentro de outra pasta. RAR e 7Z exigem o leitor de arquivos do sistema. Se ele faltar, use ZIP ou **Abrir pasta de mods** e ponha os arquivos em `<nome do mod>/romfs/`.

</details>

<details>
<summary><strong>Pacotes, busca, prioridade e recuperação de falhas</strong></summary>

Se houver várias pastas `romfs/`, **Escolher mods do pacote** substitui o campo de nome. Filtre por pasta ou seção e use **Selecionar visíveis** para acrescentar os resultados à seleção. O seletor conta as pastas marcadas que o filtro ocultou. **Instalar** inclui essas pastas e **Limpar seleção** também as desmarca. Cada pasta pode ser ativada separadamente. O seletor numera nomes repetidos e mostra quantas das 128 vagas estão livres. Mods desativados também ocupam vagas.

Em builds com o seletor nativo, deixe **Usar os pilotos como variantes** marcado para escolher os pilotos compatíveis ao lado dos originais. Desmarque para usar essas pastas como substituições comuns. Ative os mods desejados após a instalação. Uma coletânea com uma só pasta `romfs/` é instalada como um único mod. Depois da instalação, escolha os pilotos em **Usar como → Variante**.

Use **Buscar nos mods instalados** para localizar um mod pelo nome. Marque **Somente ativos** para limitar a busca aos mods ativos. Os números continuam indicando a ordem de carregamento completa. Se houver linhas ocultas, limpe os filtros para mudar a ordem dos mods.

Use a tabela para ativar, renomear, excluir ou mudar a ordem dos mods. As mudanças valem na próxima execução. Os mods mais abaixo têm prioridade quando substituem o mesmo arquivo.

Após uma falha, o launcher pode testar as substituições comuns offline até a tela de título. Ele desativa os mods que conseguiu isolar e oferece a opção **Abrir log**. Se não conseguir isolar a causa ou se o registro incluir uma variante ou pista extra, ele desativa os mods sinalizados em conjunto. Reative um por vez para identificar a causa.

Uma substituição que altera `UI/cmn/common.sarc` ou `menu.sarc` pode desativar a entrada nativa do Menu. Combine os mods manuais com os amigos da Steam. Use o importador próprio para o CTGP.

</details>

### Pistas e arenas extras

**Apenas em versões de desenvolvimento.** Prepare ou atualize o jogo com este launcher para adicionar pistas compatíveis de mods de RomFS ao lado das originais. A versão 0.9.3 aceita substituições comuns e tem um importador próprio para o CTGP.

1. Em **Mods RomFS**, clique em **Substituição** ao lado do pacote instalado. Escolha **Usar como → Pistas extras**.
2. Marque as pistas desejadas. Pesquise pelo nome da copa ou da pista ou por **Arena de batalha**. Se quiser, edite os nomes. Salve e ative o pacote.
3. Inicie o jogo offline. Pressione **L/R** na tela de copas do Grand Prix ou do VS ou na tela de arenas da Batalha. No VS e na Batalha, escolha as pistas manualmente para selecionar uma específica.

O jogo completa as vagas com as pistas e arenas originais. As pistas que usam vagas da DLC exigem o Booster Course Pass ativo. O Contra o relógio mantém as pistas e os fantasmas originais. Desative os pacotes de pistas extras antes de entrar em uma sala ou jogar online.

Cada conjunto de pistas começa com uma cópia do save normal. Mudar a seleção ou a ordem dos pacotes pode trocar o save ativo. Para retomar o progresso normal, desative os pacotes e o CTGP. Se pretende usar o mesmo conjunto de novo, mantenha as pastas `save-tracks-…` em **Abrir saves ativos**.

<details>
<summary><strong>Combinar pacotes e resolver problemas</strong></summary>

- Cabem até 48 copas extras em quatro páginas. O CTGP Deluxe ocupa 16 delas. Para combinar os pacotes, importe o CTGP com a opção padrão de 16 copas novas. A Batalha aceita até oito páginas extras.
- Mods para a mesma vaga original podem ficar em copas ou páginas de arenas diferentes. Se faltar uma miniatura, o jogo mostra a imagem original.
- Se outro mod substituir o menu de pistas ou a tabela de objetos, o launcher indica o mod e o arquivo. Desative a substituição e tente de novo.
- Se o launcher indicar que falta um objeto da pista, reinstale o pacote completo, incluindo as pastas `Data` e `MapObj`. Se dois pacotes definirem o mesmo objeto novo de formas diferentes, ative um de cada vez.
- Esse modo ignora mudanças globais, como a substituição dos menus e troféus. Pacotes que dependem de alterações no código ou de outra versão do jogo podem apresentar falhas visuais ou travar ao carregar. Desmarque a pista afetada e reinicie o jogo.

</details>

### Variantes cosméticas nativas

A variante mantém os atributos e desbloqueios originais. Em uma corrida em rede, cada PC exibe as escolhas dos seus jogadores locais. Os outros PCs veem os pilotos e as peças originais, mesmo com os mesmos mods. Substituições comuns ainda valem para todos no PC onde foram instaladas.

Abra **Usar como → Variante**. Escolha os pilotos ou as cores, ajuste os nomes se desejar, salve e ative o pacote. Para retratos, vozes ou miniaturas separados, escolha **Complemento** no segundo pacote, selecione o destino e ative os dois. Após alterar variantes, reabra o jogo pelo launcher.

<details>
<summary><strong>Nomes dos pacotes, associação de arquivos e instalações antigas</strong></summary>

Se a build for anterior ao seletor, use **Instalar → Atualizar a build**. As substituições continuam ativas até você mudar **Usar como**. As próximas alterações só exigem reabrir o jogo pelo launcher.

O importador procura retratos PNG ao lado da pasta `romfs/` de cada piloto. Para um único modelo, reconhece `tc_Chara_…^l.png` (seleção), `tc_MapChara_…^l.png` (minimapa) e `tc_edChara_…^l.png` (resultados), inclusive para cores numeradas. Os PNGs correspondentes em `romfs/UI/` têm prioridade sobre os retratos dos arquivos de menu. O jogo usa um ícone genérico para cada retrato ausente. Os originais ficam intactos. Se o conjunto ultrapassar o limite do menu, o launcher tenta miniaturas de seleção de 96 e depois de 64 pixels. Se ainda faltar espaço, desative algumas variantes.

O seletor compara os arquivos de menu do mod com os da instalação 4.0.1. Ele usa os nomes e retratos alterados de modelos e cores compatíveis e mantém os menus e os demais pilotos intactos. Cada piloto pode ter retratos diferentes na seleção, no minimapa e nos resultados. Os complementos vinculados têm prioridade para os recursos escolhidos.

O nome que você digita para cada piloto tem prioridade. Apague o texto para voltar ao nome sugerido. O launcher procura o nome no seu idioma e depois em inglês. Se a coletânea não alterar o nome, o seletor combina o nome do pacote com o piloto ou a cor original. Quando várias opções usam o mesmo modelo, elas mantêm o nome do pacote até você definir nomes individuais.

Mantenha os nomes originais dos arquivos dos pilotos de DLC. O seletor reconhece `Driver/DrvChr01.szs` a `Driver/DrvChr08.szs` e os arquivos numerados correspondentes de trajes e vozes. Por exemplo, um mod com `Driver/DrvChr08.szs` aparece entre as opções da Pauline.

Desative o mod para ocultar as opções dele. Volte a **Substituição** para aplicar todos os arquivos globalmente. O launcher guarda a configuração da variante e preserva os vínculos ao renomear o mod. Mantenha as demais substituições em outra pasta, pois o seletor reserva o mod inteiro. Arquivos `variant.json` existentes continuam funcionando.

Se uma instalação antiga indicar um ID de variante duplicado, deixe apenas uma das variantes em conflito ativa e confira os complementos dela antes de jogar. Renomear a pasta preserva o ID.

</details>

## Fontes do console

Por padrão, os diálogos usam fontes substitutas (Segoe UI antes de Arial no Windows). Para usar fontes extraídas do seu próprio Switch:

1. Com homebrew funcionando, coloque o `.nro` dos [releases do SharedFontDumper](https://github.com/simontime/SharedFontDumper/releases) em `switch/` no SD e abra pelo Homebrew Menu. Pressione **A** para extrair TTFs individuais e **+** para sair.
2. Copie a pasta `fonts` do SD para o PC.
3. Em **Jogar → Conteúdo adicional → Fontes do jogo**, use **Importar pasta de fontes**. É necessário `FontStandard.ttf` ou `nintendo_udsg-r_std_003.ttf/.bfttf`; fontes regionais/de botões são opcionais.

O interruptor **Usar fontes importadas** seleciona as fontes do console. Desligue para usar a fonte do sistema e manter os arquivos importados. As mudanças valem no próximo início. `shared_font.bin` e arquivos de firmware não são aceitos.

## Gráficos

Feche o jogo, abra **Configurações → Configurações do jogo → Imagem** e escolha **Qualidade gráfica**.

- **Original** — Comece aqui. A proporção padrão é 16:9.
- **Médio** — Experimente primeiro se a corrida ficar lenta. Renderiza em 75% e amplia com FSR 1.
- **Leve** — Renderiza em 50%, amplia com FSR 1 e desliga o Bloom.

Médio e Leve podem pular atualizações das câmeras para ajudar a manter a velocidade do jogo. Alterar opções individuais pode mudar o perfil para **Personalizado**. Escolha **Salvar configurações** e inicie o jogo.

<details>
<summary><strong>Ultrawide, distância da câmera e Bloom</strong></summary>

**Proporção:** Original 16:9, Esticar ou **Ultrawide (experimental)**. No Windows, o ultrawide mostra mais da pista entre 16:9 e 32:9 e mantém o HUD proporcional. Funciona no Contra o Relógio, no Grand Prix, no VS local com ou sem equipes e nos cinco modos de batalha local com um jogador local, além do VS mundial online. O modo espectador, a tela dividida e os replays mantêm o enquadramento em 16:9. Clique em **Salvar configurações** antes de iniciar o jogo.

**Distância da câmera de pilotagem:** de 75% a 150% (100% é a original). Afasta ou aproxima as câmeras frontal e traseira nessas mesmas corridas. O close-up inicial mantém a distância original.

**Bloom:** ligado por padrão. Desligado, remove o halo em torno das superfícies luminosas; as próprias luzes continuam acesas.

</details>

<details>
<summary><strong>Resolução, FSR e DLSS</strong></summary>

O **tamanho da janela** define o tamanho inicial no modo janela. Escolha de 25% (320×180) a 100% (1280×720, padrão) em **Imagem** no launcher ou em **F1 → Ajustes → Tela**. Salve e reabra o jogo. Você ainda pode redimensionar a janela manualmente ou pressionar F11 para jogar em tela cheia.

A **resolução interna** determina quantos pixels o jogo desenha. Em 2×, o jogo renderiza a 3840×2160 mesmo em uma janela de 1080p. Confira os tamanhos de entrada e saída na última sessão em Configurações.

A opção **Dinâmica** desenha menos pixels quando a corrida fica lenta e volta a subir quando a placa de vídeo tem folga. PCs com vídeo integrado começam com ela até você escolher uma resolução.

**Ampliação:** escolha uma resolução interna menor, como **75%**, e um método:

| Método | Disponibilidade |
| --- | --- |
| Bilinear, FSR 1 | Integrados |
| FSR 3.1.6 | Componente opcional |
| FSR 4.1.2 | Componente opcional, GPUs RDNA 4 compatíveis |
| DLSS Super Resolution | Componente opcional, GPUs RTX compatíveis |

Os componentes opcionais são baixados do fabricante depois que você aceita os termos no launcher. O painel mostra o método e as dimensões informados pelo jogo; a resolução real pode ser arredondada para os alvos de renderização. Se um provedor for recusado, o jogo usa a ampliação integrada. No jogo, **F1 → Ajustes → Gráficos** mostra a mesma lista; reabra o jogo pelo launcher para carregar outro provedor temporal.

No Linux, os ampliadores temporais e a geração de quadros FSR 3 são compilados no seu PC a partir do SDK do fabricante, na aba **FSR** do launcher, depois que você aceita a licença. Abra essa aba pela barra lateral ou pelo atalho abaixo do seletor de ampliação em Imagem e escolha a **Versão** em **Ampliação**. Para testar a ampliação temporal separadamente, desative a **Geração de quadros** e reinicie o jogo.

</details>

<details>
<summary><strong>Tela dividida, geração de quadros e contador de FPS</strong></summary>

Veja [como configurar a tela dividida](#tela-dividida) para ativar cinco a oito jogadores.

Ao migrar da versão 0.8.1, conclua **Instalar → Atualizar a build** para aplicar a [correção do VS para 5 a 8 jogadores](log/controllers.md). Assim o jogo mantém os jogadores 5 a 8 registrados entre corridas e evita uma falha ao sair pelo menu de pausa após a troca de pista.

**60 FPS em tela dividida com 3 a 8 jogadores** controla a frequência de atualização de cada tela. Com a opção desativada por padrão, a meta é de 30 FPS por tela. Com cinco a oito jogadores, o jogo alterna entre as telas 1–4 e 5–8. Ativar os 60 FPS define a meta de atualizar todas as telas a cada quadro e aumenta a carga da GPU. Se o PC atrasar, a opção de pular quadros ainda pode reduzir essa frequência.

**Geração de quadros (experimental, desligada por padrão):** interpola uma imagem entre quadros renderizados. Isso aumenta a taxa de saída sem acelerar a simulação. Exige monitor de alta frequência e folga na GPU, e não elimina engasgos de shaders.

**Contador de FPS:** mostra os FPS do jogo, os FPS de saída e os milissegundos por quadro do jogo.

Antes da corrida, ative **F1 → Ajustes → Interface → Mostrar FPS**. **Por jogador** compara a frequência média das câmeras com a meta. Por exemplo, 30 / 60 Hz indica cerca de 30 atualizações por segundo para cada câmera com meta de 60. Quadros gerados ficam de fora. Se a opção não aparecer, atualize a build.

</details>

## Menu do jogo e configurações

- **No jogo** — Pressione **F1**, **Home/Guide** ou **Menos + Mais**. Troque de seção com **L/R** e volte com **B**. Os ajustes são salvos automaticamente. Em uma corrida multijogador local, F1 abre a pausa. Altere os ajustes compartilhados antes da corrida.
- **No launcher** — Feche o jogo e aguarde o fim da preparação. Abra **Configurações → Configurações do jogo** e escolha **Salvar configurações**. **Recarregar do jogo** lê as alterações feitas no F1.
- **Para reiniciar** — **Sair → Reiniciar jogo** reinicia no mesmo processo. Se a opção exigir uma nova abertura, escolha **Voltar ao launcher** e abra o jogo de novo. **Sair para a área de trabalho** fecha as duas janelas quando o launcher está aberto.

Para mudar a câmera de um jogador, abra as estatísticas do kart ou pause o jogo e incline o analógico direito para um dos lados. Escolha terceira pessoa (padrão) ou primeira pessoa pelo veículo ou pelo personagem. Clique no painel de câmera do jogador ou pressione o analógico de um Joy-Con na horizontal para alternar as vistas.

<details>
<summary><strong>Áudio, tela e tempo dos quadros</strong></summary>

- No launcher, **Configurações → Configurações do jogo → Áudio → Áudio dos vídeos** ativa a trilha sonora dos créditos do jogo base.
- **Áudio → Música das pistas** — Desative a opção para silenciar a música das pistas e da Superestrela sem desligar os efeitos sonoros.
- **Áudio → Canais de áudio** — O padrão é estéreo. O modo 5.1 experimental volta para estéreo quando não há seis canais disponíveis. A opção automática solicita 5.1 se a SDL detectar pelo menos seis canais. Reabra o jogo pelo launcher para aplicar a mudança.
- **Avançado → Pular quadros** — Ative a opção para reutilizar imagens já renderizadas quando uma corrida solo ou em tela dividida ficar lenta. A opção vem desativada.

No **F1 → Ajustes** nativo, escolha o monitor e a apresentação em **Tela** e a saída em **Áudio**. Feche o jogo e reabra pelo launcher para aplicar essas opções e o filtro anisotrópico em **Gráficos**. O número do monitor segue a ordem do SDL e pode mudar ao reconectar as telas. Saídas de áudio com nomes iguais compartilham uma opção. Se a saída não estiver disponível, o jogo tenta a padrão. A apresentação automática preserva a preferência por Mailbox. VSync usa FIFO. Imediato pode causar cortes na imagem. Modos indisponíveis usam FIFO. `LARECOMP_VK_PRESENT` tem prioridade.

**Jogabilidade → Câmera P1** usa a mesma seleção do menu de pausa para o primeiro jogador durante a sessão. **Avançado** mostra a taxa de renderização, o tempo médio por quadro e a taxa de saída com quadros gerados. Com um provedor ativo, a interpolação interna de 120 FPS fica suspensa. Se o provedor não informar a contagem, **Quadros enviados** indica quantos quadros o jogo enviou ao provedor. Os valores são atualizados a cada segundo enquanto o menu está aberto e não medem a velocidade da simulação.

**Tela → Ocultar cursor** vem ativado. Em tela cheia, o ponteiro some após dois segundos de inatividade. Usar o mouse, abrir o menu F1 ou sair da tela cheia faz o ponteiro voltar.

</details>

<details>
<summary><strong>Temas do menu, botão Home e ajuda</strong></summary>

O Nativo é o tema padrão do menu do jogo. Neon combina violeta e turquesa, Glacial usa azul e Brasa combina cobre e vinho. As três variações usam os painéis e cursores do jogo. Os avisos também acompanham as cores escolhidas.

Abra o menu com **Home/Guide**, **Menos + Mais** (Back + Start), **F1** ou a chave inglesa. Se o Home deve ficar com o sistema (na Steam ele abre o menu da própria Steam, por exemplo para sair do jogo), desligue **Controles → Home abre os ajustes**; Menos + Mais continua abrindo o menu. Em **Ajustes → Interface → Tema do menu**, use esquerda e direita para experimentar as cores. Os botões de ombro L/R (LB/RB) trocam a seção. B volta um nível. Também é possível escolher em **Configurações → Configurações do jogo → Imagem** no launcher.

O botão **Info** do menu principal abre a janela local **How to Play**, com controles, drift, itens, assistências e modos. Feche com **Back to game** ou Esc.

</details>

<details>
<summary><strong>Gerenciar mods e perfis pelo F1</strong></summary>

**Mods → Perfis de mods** guarda a ordem e a seleção em três perfis locais. Escolha o perfil, digite um nome opcional e confirme **Salvar seleção atual**. O perfil inclui todos os mods, mesmo durante uma busca. **Carregar perfil** exige as mesmas pastas de mods. Se alguma mudou, a seleção é preservada. O perfil não inclui os arquivos dos mods.

**F1 → Mods** lista os mods instalados em ordem de carregamento. Busque por nome, autor ou categoria. Abra um mod e selecione o nome para ativá-lo ou desativá-lo. Use esquerda ou direita em **Ordem de carga** para mudar sua posição na lista completa, mesmo com a busca ativa. Se dois mods ativos substituírem o mesmo arquivo, o último tem prioridade. Salve seu progresso e volte à lista. Para substituições comuns, confirme **Reiniciar para aplicar**. Mudanças em variantes ou pistas extras exigem reabrir o jogo. Com pistas extras ativas, isso vale para qualquer alteração nos mods ou perfis. Ao ver **Reabrir o jogo**, feche o jogo e abra-o de novo pelo launcher. Instale ou remova mods em **Jogar → Conteúdo adicional** no launcher.

</details>

## Atualização, modo portátil e desinstalação

**Pasta de dados.** No launcher, abra **Suporte → Abrir pasta de dados**. O padrão do Windows é `%LOCALAPPDATA%\MK8-online\data`. Consulte também o [modo portátil](#atualize-sua-cópia) e o [Linux](LINUX.md#instalação).

### Faça um backup

Em **Jogar → Saves**, use **Abrir saves ativos** para localizar o progresso ou **Abrir backups de importação** para ver as cópias feitas antes das importações. Feche o jogo e o launcher antes de copiar os arquivos. Para um backup completo, copie a pasta de dados ativa, inclusive `imports`, `dlc`, perfis e saves. Guarde os arquivos originais do jogo e as chaves à parte.

### Atualize sua cópia

- **Instalador do Windows ou pacote do Linux** — Escolha **Suporte → Verificar atualizações → Atualizar agora**.
- **Portátil do Windows** — Mantenha `portable.txt` e `portable/` ao lado do `Launcher.exe`. Até a 0.8.1, baixe o ZIP portátil, feche as duas janelas e substitua apenas o `Launcher.exe`. A partir da 0.9.0, use **Atualizar agora**.
- **RecompLauncher** — Atualize o MK8-online pelo RecompLauncher. O atualizador interno fica desativado nessas instalações.

Se o launcher pedir, use **Instalar → Preparar jogo → Atualizar a build**. Aguarde o término para jogar. O launcher reaproveita arquivos compatíveis. Ao atualizar da versão 0.8.1, reserve tempo para uma compilação completa.

<details>
<summary><strong>Mover uma instalação portátil do Windows ou trocar de unidade</strong></summary>

Os saves e as configurações ficam em `portable/data/` por padrão. Uma cópia instalada separadamente no Windows usa outra pasta.

**Mover ou fazer backup de uma cópia portátil.** Abra o launcher uma vez antes de movê-lo. Em **Suporte → Modo portátil**, escolha **Abrir pasta portátil**. Feche o jogo e o launcher e copie ou mova a pasta inteira, incluindo `Launcher.exe`, `portable.txt` e `portable/`. Abra a cópia no novo local para corrigir os caminhos internos e o ambiente Python. O launcher guarda os metadados anteriores em `portable/.relocation-backups/`. Aponte os atalhos da área de trabalho ou da Steam para o novo executável. Arquivos selecionados fora de `portable/` continuam nos caminhos originais. Se usar `--data-dir` fora da pasta portátil, faça backup dessa pasta separadamente e mantenha o atalho apontando para ela.

No Windows, versões antigas podem compartilhar arquivos entre `imports` e `game-data`. Mantenha as duas pastas. Uma ferramenta que preserve links físicos evita duplicar os arquivos ao mudar de unidade.

</details>

<details>
<summary><strong>Iniciar diretamente o jogo preparado e gerenciar as ferramentas</strong></summary>

**Inicialização direta:** `Launcher.exe --play` abre o jogo solo já preparado sem a janela do launcher. Acrescente `--data-dir "D:\MK8\data"` para selecionar dados existentes. As validações de arquivos, Vulkan e bloqueios continuam; não instala ferramentas nem recompila. Erros retornam código de saída diferente de zero. Para entrar em salas Steam ou fazer login online, use a janela do launcher.

Após uma atualização, conclua a etapa **Instalar → Preparar jogo → Ferramentas**. O launcher verifica as ferramentas ativas e remove as versões antigas que reconhece. Mantenha as ferramentas ativas para reparos e recompilações.

</details>

### Desinstalar

**Instalador do Windows** — Execute o `Uninstall.exe` ao lado do `Launcher.exe`. Mantenha a opção padrão para preservar os dados. Selecione a mesma pasta ao reinstalar.

**ZIP portátil** — Após fazer o backup, guarde a pasta extraída em outro local. Ela contém os dados do jogo por padrão. Não há desinstalador separado.

**Linux ou RecompLauncher** — Faça uma cópia da pasta de dados indicada acima. Use o método que gerencia sua instalação para remover o programa.

## Importar saves

**A importação substitui o save inteiro do modo escolhido.** Feche o jogo primeiro.

1. Abra **Jogar → Saves → Importar save**. Extraia arquivos ZIP antes de escolher a pasta da conta da versão 4.0.1 que contém diretamente o `userdata.dat`.
2. Escolha **Jogo normal** ou **CTGP Deluxe**. Confira o destino antes de confirmar. O launcher faz uma cópia do save existente e importa o progresso, os fantasmas e os replays do MKTV compatíveis.
3. Para desfazer, escolha **Abrir backups de importação**. Importe a pasta do backup no mesmo modo e confira seu progresso antes de apagar qualquer cópia.

<details>
<summary><strong>Recuperação manual e saves de emuladores</strong></summary>

Para a recuperação manual, feche as duas janelas. Mova o `save_0` atual para outro local antes de copiar o backup como `save_0`. Use `user-no-mii/save` para o jogo normal ou `user-no-mii/save-ctgp` para o CTGP.

A importação aceita o formato de save da versão 4.0.1. Um emulador pode gravar outro formato quando executa uma versão anterior do jogo. Antes de exportar de um jogo na versão 4.0.1, confira se ele mostra o progresso que você quer importar.

</details>

## Relatar um problema

**Se o jogo travar, deixe a janela aberta.** Use **Alt+Tab** para voltar ao launcher e escolha **Suporte → Gerar relatório** antes de fechar o jogo. O launcher tenta registrar onde o jogo parou e gera o ZIP mesmo se o jogo não responder.

1. Gere o relatório antes de iniciar outra partida. Em caso de problema entre dois PCs, peça um relatório de cada um.
2. **Revise o ZIP antes de compartilhar.** Ele pode incluir logs de partidas anteriores. O filtro tenta ocultar a pasta do perfil e o nome de usuário do sistema, mas outros caminhos e nomes podem aparecer. As capturas opcionais mostram a imagem original. Exclua dados privados e imagens indesejadas. Nunca publique arquivos do jogo, saves ou chaves.
3. [Abra uma issue](https://github.com/Vnnc1/MK8-online/issues/new) com a versão, o sistema, a CPU, a GPU, os passos e o resultado esperado e observado. Anexe o ZIP revisado. O **Suporte** pode preparar o rascunho. O envio é manual.

### Se o problema se repetir

Antes de iniciar o jogo, selecione **Suporte → Modo de depuração** e escolha um perfil para uma execução. Quando o problema aparecer, pressione **F10**, continue jogando por cinco segundos e gere o relatório. Dá para marcar três incidentes por execução. As capturas de tela são opcionais e vêm desativadas.

<details>
<summary><strong>Perfis, duração das capturas e registros automáticos de engasgos</strong></summary>

Em **Suporte → Modo de depuração**, escolha um perfil antes de iniciar o jogo. **Geral** registra threads em esperas prolongadas. **Desempenho** também registra memória de vídeo e texturas. **Gráficos** acrescenta detalhes dos alvos de renderização em esperas longas por shaders. **Controles** conta leituras e registra os botões usados pelo jogador 2 em cada intervalo.

Para investigar engasgos no Windows, escolha **Desempenho**. Com o runtime atualizado, esse perfil registra os totais de memória. **Gráficos** examina a memória em detalhe a cada dez segundos e pode causar uma breve pausa.

A depuração pode afetar o desempenho. Vale para uma execução. Escolha **Desativado** para cancelar. Se o launcher indicar que o jogo precisa de atualização para usar **F10**, prepare-o novamente uma vez. Trocar de perfil dispensa recompilação. Mantenha pelo menos 4,25 GiB livres.

1. Se quiser incluir uma imagem da janela do jogo, marque a opção antes de jogar. Ela vem desmarcada. A captura pode causar uma breve pausa e mostrar nomes de jogadores sem ocultá-los.
2. Pressione **F10** assim que perceber o problema. O registro inclui até 30 segundos anteriores (limite de 4.096 quadros) e cinco segundos seguintes. A imagem opcional mostra o próximo quadro apresentado. Se o jogo parar de apresentar quadros, use o relatório de travamento do launcher.
3. Aguarde cinco segundos com o jogo em execução. Nesse intervalo, novas solicitações são ignoradas. É possível registrar até três incidentes por execução.
4. Gere o relatório antes de fechar o launcher ou iniciar outra partida. Se você ativou as capturas, pode omitir as imagens deste ZIP sem alterar a próxima execução. A aba Suporte mostra quantas imagens entraram no último ZIP. Confira o arquivo antes de compartilhá-lo. Ele inclui o perfil usado e dados de hardware. O modo não grava vídeo, áudio ou sequências de comandos nem envia o relatório automaticamente.

Com o runtime atualizado, o primeiro intervalo entre quadros acima de 100 ms e abaixo de 2 s durante uma pista gera `hitch.log` automaticamente. O detector aguarda cinco segundos após a entrada na pista ou uma pausa de pelo menos dois segundos. Ignora o menu identificado como Gu_Menu e as capturas manuais em andamento. Esse registro usa o mesmo histórico, sem imagem, e preserva os três registros de F10. Use F10 para problemas visuais que não afetam o tempo entre quadros.

</details>

## Solução de problemas

**O jogo não conecta**

Atualize a build do jogo e desative os pacotes de pistas adicionais. Para isolar um problema de conexão, teste também com o CTGP desativado. Selecione **Jogar on-line** de novo. Se aparecer **Continue no launcher**, [escolha a conta](#conexão-durante-o-jogo). Se a falha persistir, informe o serviço e, se souber, se usou conexão direta ou relay.
**O jogo travou ou fechou sozinho**

Se a janela ainda estiver aberta, mantenha-a assim. [Gere um relatório](#relatar-um-problema) antes de abrir outro jogo. Se o launcher já salvou um ZIP da falha, procure em **Suporte**.

**A janela do launcher fica em branco no Ubuntu**

[Inicie pelo terminal](LINUX.md#iniciar) e guarde o primeiro erro. Se faltar o WebKitGTK, instale `libwebkit2gtk-4.1-0`. A janela em branco por si só não exige recompilar o jogo.

**A preparação parou**

Abra **Instalar → Preparar jogo → Ferramentas** e leia o primeiro erro. Após corrigi-lo, use **Tentar de novo**. Em caso de erro de RomFS com `MAX_PATH` numa versão antiga, atualize o launcher e tente de novo com a mesma pasta de dados. No Ubuntu, confira a [instalação dos pacotes](LINUX.md#pacotes-do-ubuntu-2404).

**A atualização ou o DLC não aparece**

Conclua **Instalar → Preparar jogo → Atualizar a build** se o launcher pedir. Para pistas ausentes, confira o [interruptor e o log do Booster Course Pass](#dlc-booster-course-pass).

**O jogo engasga ou fica lento**

Um efeito novo pode causar um engasgo na primeira vez. Repita a pista. Se a lentidão persistir, experimente o perfil [Médio](#gráficos) e gere um relatório de desempenho.

**Meu controle não responde**

[Escolha o jogador 1](#controles) na tela de título. Se a falha continuar, inclua o modelo e o tipo de conexão no relatório.

**Meus amigos da Steam não aparecem**

Confira a integração com a Steam, mantenha os dois launchers abertos e veja [como configurar a sala](#salas-steam-com-amigos). Os mesmos passos cobrem o erro de `SteamAPI_SteamFriends_v017` ausente.

**O Linux não encontra o Python 3.12**

Confira a conexão para baixar a cópia privada. Para usar o interpretador instalado, [indique o caminho do Python](LINUX.md#outras-distribuições-arch-cachyos-fedora) e reabra o launcher.
