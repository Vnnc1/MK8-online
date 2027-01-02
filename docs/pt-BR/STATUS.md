# Estado do projeto

[English](../en/STATUS.md) · **Português (Brasil)** · 31/12/2026 · [Notas da versão 0.10.1](../releases/0.10.1.md)

## Pendências

- **A corrida engasga na primeira volta.** O jogo pode parar por 2 a 5 segundos ao preparar os efeitos de água de Dolphin Shoals pela primeira vez. Repita a pista. Se a lentidão continuar, experimente o perfil [Médio](GUIDE.md#gráficos) e anote a velocidade do jogo e os FPS por jogador.
- **O uso de memória de vídeo cresce ao trocar de pista.** Parte da memória fica reservada ao voltar ao menu. Se o desempenho cair ou o jogo fechar, anote a ordem das pistas, a resolução e a volta em que o problema começou.
- **Luz ou água com defeito.** A [correção em Ice Ice Outpost](log/graphics.md) cobre a borda reta na iluminação. Ainda precisamos de exemplos da água piscando (#374), dos retângulos de luz em pistas escuras e dos faróis no CTGP. Informe a pista e a câmera usada. Ative o [modo de depuração](GUIDE.md#se-o-problema-se-repetir) antes de iniciar o jogo e pressione **F10** quando a falha ocorrer.
- **O Mii muda após importar um save.** O save contém uma cópia do Mii. Compare o piloto no jogo com o [perfil no launcher](GUIDE.md#mii) antes de substituir outro save.

Se o problema persistir, [gere e revise um relatório](GUIDE.md#relatar-um-problema). Inclua os passos para repetir a falha. Para problemas de instalação, consulte a [solução de problemas](GUIDE.md#solução-de-problemas).

## Teste público 0.10.1

**Iniciar jogo** abre uma partida local, a menos que você já tenha entrado em uma sala. Escolha **Jogar on-line** ou os fantasmas online do Contra-relógio para se conectar sem reiniciar. Na aba **Online**, gerencie as contas e escolha o serviço padrão. [Como se conectar](GUIDE.md#conexão-durante-o-jogo) · [Detalhes dos testes](log/steam-multiplayer.md#conexão-a-partir-do-jogo)

Na versão 0.10.0, Windows e Ubuntu concluíram juntos as três voltas de uma corrida em LAN. No Windows, um jogador concluiu uma corrida no modo Mundial em cada serviço público e voltou ao modo local após as duas. Depois de correr no Infinity, iniciou uma corrida local e chegou ao menu online do Rustendo sem reiniciar o jogo. [Resultados dos testes](log/steam-multiplayer.md#verificação)

## Atualização da versão 0.10.0

Mantenha a pasta de dados e escolha **Instalar → Atualizar a build** após atualizar o launcher. As correções das copas personalizadas exigem recompilar o jogo inteiro. O launcher pode reaproveitar os arquivos extraídos do jogo. [Faça um backup](GUIDE.md#faça-um-backup)

Os [testes dos pacotes da 0.10.1](log/launcher-install.md) cobriram o instalador e o ZIP portátil do Windows, o AppImage e o tar.gz do Linux. As quatro atualizações a partir da 0.10.0 preservaram um save de teste. Os atualizadores da edição portátil e do Linux também restauraram a 0.10.0 após uma falha de inicialização simulada.

Os relatos mais úteis são os de PCs com um driver da Intel anterior ao 31.0.101.2145, os daqueles em que a preparação parou com 0xC0000409 e os do launcher com um controle físico.

## Qualificação

Os resultados incluem versões anteriores. A verificação de todas as pistas não foi repetida na 0.10.1.

- **Corridas.** A Taça Cogumelo foi concluída e o progresso persistiu após reiniciar. As 160 pistas abriram no Contrarrelógio (48 do jogo base, 48 do DLC e 64 do CTGP). Abrir uma pista só confirma o carregamento.
- **DLC.** A [importação ou reinstalação verificada](log/ctgp-dlc.md) ativa o Booster Course Pass. A atualização mantém a [opção anterior](GUIDE.md#dlc-booster-course-pass).
- **Tela dividida.** No [teste com seis jogadores](log/controllers.md), os jogadores cinco e seis mantiveram o controle na segunda pista e a saída pela pausa voltou ao menu no Windows e no Ubuntu. O teste usou comandos por script. O modo para cinco a oito jogadores continua experimental.
- **Multijogador.** No Windows, um jogador concluiu uma corrida mundial no Infinity com variantes locais. O teste identificou os quatro adversários como remotos. Com variantes, o Rustendo só foi testado em simulação. Falta uma corrida Steam completa entre dois PCs.
- **Mods.** Com as duas coleções de teste ativas, o [seletor](GUIDE.md#variantes-cosméticas-nativas) registrou 238 opções e preservou os retratos originais.
- **Linux.** Os pacotes AppImage e tar.gz foram testados no Ubuntu 24.04. Um Legion Go iniciou o modo solo no modo de jogo com a AppImage de teste da [#232](https://github.com/Vnnc1/MK8-online/issues/232). Com a integração com a Steam desativada, o launcher também preserva o ID do atalho (#469). Faltam o reteste dessa opção no modo de jogo e uma corrida completa no Steam Deck físico.

Os indicadores `gameplay_verified` e `multiplayer_verified` continuam em `false`. A validação completa exige menu, corrida inteira, reinício com o save, imagem, áudio, controle e velocidade do relógio no mesmo teste. O multijogador exige uma verificação separada em duas máquinas. Veja o [roteiro de testes](ROADMAP.md).

## Última validação local

**Música da Superestrela no Windows.** Em uma corrida VS só com estrelas, a versão 0.10.1 tocava o tema de uma pista extra mesmo com a substituição ativa. A versão em desenvolvimento enviou a [substituição](log/ctgp-dlc.md#música-da-superestrela) ao mixer e manteve as músicas da pista na apresentação, na largada e na volta.

**Wii Remote Plus no Windows.** A versão em desenvolvimento oferece [controles na horizontal e com o Nunchuk](GUIDE.md). Um jogador verificou a direção no modo solo, os ícones de cada jogador após inverter P1 e P2, a reconexão com **2** e **Power** e a troca do Nunchuk nas duas telas de registro. [Detalhes e limites dos testes](log/controllers.md#wii-remote-plus)

**Launcher no Linux.** Os pacotes locais com a correção do iterador de `glib` passaram nos [testes de instalação, atualização e reversão](log/launcher-install.md#iterador-de-strings-no-linux--01012027) no Ubuntu 24.04. Os pacotes publicados da 0.10.1 são anteriores a essa correção.

**0.10.1.** Na prévia do Windows, um jogador concluiu um Grand Prix de quatro pistas personalizadas e confirmou a exibição do servidor e da velocidade no GameBanana. No Windows, o [launcher](log/launcher-install.md) limitou a seleção de texto aos campos editáveis e desativou as sugestões do histórico de formulários do WebView2. Em [Pistas extras](log/ctgp-dlc.md#pistas-e-arenas-extras), o VS agora bloqueia as vagas sem pista. As copas de RomFS com pistas mostram o título localizado **Taça modificada**. As vazias ficam sem título. O Grand Prix exige copas completas. No Windows, concluímos corridas de três voltas no VS com arquivos de áudio adicionais e objetos de cenário tanto na pasta compartilhada quanto na pasta da pista. No Ubuntu, um Grand Prix de 200 cc com pistas originais em quatro vagas extras voltou ao menu após a classificação.

O [importador do CTGP Deluxe](log/ctgp-dlc.md#inicialização-offline-na-0100) aceita apenas a versão 1.1.1 em novas importações e substituições. No Windows, as 64 pistas conferiram com o pacote já instalado. As importações recusadas preservaram o pacote, a opção de ativação e o save de teste.

O modo [Pistas extras](GUIDE.md#pistas-e-arenas-extras) acrescenta pistas e arenas ao lado das originais em partidas offline. Juntos, os testes no Windows e no Ubuntu chegaram ao início da partida nas 96 pistas e oito arenas do pacote de SitBar. No Windows, o teste também concluiu a 1-Up Cup. Water Park T agora carrega com as rampas do mod nos dois sistemas. O Contra o relógio mantém as pistas originais. [Testes e limitações](log/ctgp-dlc.md#pistas-e-arenas-extras)

Em um notebook com Intel UHD, a resolução **Dinâmica** ficou em 59–60 FPS em Mario Kart Stadium e Wario’s Gold Mine. Em 1920×1080, desenhou de 1152×648 a 1536×864, onde a 0.9.2 ficava quase sempre em 768×432. Com 1344×756 fixo, Gold Mine foi de cerca de 45 para 55–60 FPS. O registro explica a [regra da resolução](log/graphics.md#resolução-dinâmica-pelo-tempo-de-gpu--27122026), o [tamanho da cena 3D](log/graphics.md#a-cena-3d-muda-de-tamanho-em-passos--27122026) e o [FSR 1 mais leve](log/graphics.md#fsr-1-em-uma-passada-nas-gpus-integradas--27122026).

Os drivers da Intel para Windows anteriores ao 31.0.101.2145 fechavam o jogo na primeira cena 3D (#340, #426, #503). A correção passou com a falha do driver emulada em um mais novo. Falta a confirmação em um PC com um desses drivers. [Drivers Intel antigos](log/graphics.md#drivers-intel-antigos-fechavam-o-jogo-na-primeira-cena-3d-340-426-503--27122026)

Quando uma tecla no título deixa o jogador 1 no teclado, o próximo botão do controle agora devolve o jogador 1 a ele enquanto você joga sozinho (#422, #480). O teste foi feito no jogo com um controle virtual. [Registro de controles](log/controllers.md#o-controle-volta-a-ser-o-jogador-1-depois-do-título-422-480--27122026)

Com o [Steam Input no Linux](log/controllers.md#steam-input-no-linux-419-500--28122026), o launcher em desenvolvimento manteve o controle virtual da Steam e um controle de Xbox independente sem contar o Steam Controller físico duas vezes. O teste no Ubuntu usou dispositivos simulados. Falta verificar com um Steam Controller real.

A navegação no launcher com dicas automáticas e manuais para Xbox, PlayStation e Switch passou no teste com controle padrão simulado no Edge para Windows. Falta verificar controles físicos e Linux. [Escopo do teste](log/launcher-install.md#navegação-com-controle)

No Windows, o jogo e os resultados agora seguem o mesmo idioma de exibição com **Auto**. O teste dos ajustes compilados cobre espanhol da Espanha e da América Latina, chinês simplificado e tradicional, português e o uso do inglês como alternativa. [Testes de idioma](log/integration.md#idioma-automático-do-jogo-no-windows)

Ao concluir uma atualização só do runtime, o launcher agora verifica [cópias redundantes do jogo](log/launcher-install.md#atualizações-só-do-runtime-484), como na compilação completa. Se a atualização falhar, as cópias antigas permanecem no disco.

No Windows, o perfil de depuração **Desempenho** agora dispensa a varredura detalhada da memória. Em Mario Kart Stadium, a 200 cc, os seis quadros após os relatórios de memória passaram de 57–72 ms para 16–17 ms. Ainda houve pausas ao carregar pistas. [Medições dos tempos de quadro](log/performance.md#tempos-de-quadro-no-windows-460)

O launcher e o F1 compartilham o tamanho inicial da janela. No Windows, 25% abriu em 320×180 e o padrão continuou em 1280×720. A tela cheia ocupou todo o monitor. [Registro de gráficos](log/graphics.md#tamanho-inicial-da-janela-323)

<details>
<summary>Outras verificações registradas em builds anteriores</summary>

- O launcher verifica a versão dos metadados ao selecionar uma pasta extraída. Se faltarem os metadados da 4.0.1, a preparação orienta a selecionar uma pasta atualizada ou os pacotes de jogo base e atualização. [Verificação de pasta extraída](log/launcher-install.md#verificação-da-pasta-extraída-269)
- O launcher e o menu Controles do F1 compartilham uma zona morta de 0 a 50% para os dois analógicos. O padrão preserva a resposta anterior. [Registro de controles](log/controllers.md#zona-morta-ajustável-nos-analógicos)
- Build limpa com jogo, atualização, DLC e chaves de uma vez: 26,7 min, DLC importada em cerca de 20 s, corrida aberta pelo launcher a 60 FPS.
- Menu principal em chinês simplificado; mod de RomFS servindo o vídeo do menu.

No Windows, o buffer final de exibição acompanhou a resolução interna em Sunshine Airport com FSR 1 selecionado (#390). Em 4× com Bilinear, a imagem de 7680×4320 chegou à janela de 3840×2160. Falta verificar os rastros com DLSS.

</details>

## Medições

Na RX 580 2048SP, as médias nos trechos medidos da Taça Cogumelo ficaram entre 59,97 e 59,99 FPS. Veja os [dados por pista](log/performance.md#medições-anteriores-na-rx-580) e os [testes de tela dividida](log/performance.md#tela-dividida-local). O resultado depende do equipamento, do modo e da pista.

## Como atualizar esta página

Substitua as conclusões desatualizadas aqui e no [resumo em inglês](../en/STATUS.md). Guarde as evidências no [registro técnico](log/README.md) e o histórico nas [notas de versão](../releases/).
