# Pendências e roteiro

[English](../en/ROADMAP.md) · **Português** · [Resumo do estado](STATUS.md)

Para saber o que já funciona e o que fazer em caso de falha, veja as [pendências conhecidas](STATUS.md#pendências). Este roteiro reúne testes que ainda faltam e investigações em andamento. [Como ajudar](#como-ajudar)

## Versão 0.10.1

Os [testes dos pacotes](log/launcher-install.md) cobriram instalações novas e atualizações a partir da 0.10.0. Um jogador concluiu um Grand Prix personalizado no Windows. No Ubuntu, os [testes das copas personalizadas](log/ctgp-dlc.md#pistas-e-arenas-extras) passaram com pistas originais em vagas extras. Falta testar no Linux corridas em pistas personalizadas com objetos de cenário próprios e arquivos de áudio adicionais.

- **Acompanhamento da versão.** Rodar o jogo em um PC com driver da Intel anterior ao 31.0.101.2145 (#340, #426, #503) e prepará-lo em um dos que fechavam a tradução com 0xC0000409 (#424, #509). Importar uma cópia real de cartucho convertida em NSP (#279, #506).
- **Correções anteriores.** Verificar as falhas gráficas no Intel N97 (#491) e o espaço recuperado após uma atualização do runtime (#484). Testar o atalho de jogo não Steam no Modo Jogo do SteamOS (#469) e comparar a velocidade com dois jogadores em 1× e 3× após os [testes de início da corrida](log/graphics.md#resolução-interna-com-dois-jogadores-441).
- **Variantes em rede.** Uma corrida mundial com variantes foi concluída no Infinity no Windows. Falta testar uma corrida com variantes no Rustendo público e ampliar os testes entre Windows e Linux. Até quatro jogadores locais podem usar o [seletor](GUIDE.md#variantes-cosméticas-nativas).
- **Controles e tela dividida.** Com um controle físico, use o [launcher](GUIDE.md#o-launcher-com-um-controle) e devolva o jogador 1 ao controle depois de uma tecla no título (#422, #480). Em seguida, abra o menu de atribuição com **+** após passar de cinco para três e de sete para quatro jogadores. Confira o número de linhas e repita o [teste de duas pistas com saída pela pausa](log/controllers.md) com cinco a oito jogadores.
- **Desempenho.** Comparar a resolução **Dinâmica** em AMD, NVIDIA e no Steam Deck. Comparar a frequência de atualização por jogador e a velocidade da corrida em mais GPUs. A [gravação paralela dos comandos gráficos](log/performance.md#tela-dividida-local) varia com o número de jogadores e a meta de cada câmera.
- **Fluxo online.** Repetir no Linux o [teste do Windows](log/steam-multiplayer.md#verificação). Correr nos dois serviços, voltar ao modo local e trocar de serviço sem reiniciar. Conferir se o launcher bloqueia conexões com o CTGP Deluxe ou as pistas extras ativadas.

## Multijogador

- Concluir uma corrida Steam entre dois PCs com contas diferentes. Testar o convite, a entrada, os resultados e a reconexão à mesma sala (#32). Registrar possíveis conflitos com a DLL da Steam.
- Repetir o teste de sala de amigos em redes diferentes no Rustendo e no Infinity. Anotar em qual tela a sala aparece e se os dois PCs chegam à corrida.
- Repetir em mais PCs a [corrida em LAN entre Windows e Ubuntu](log/steam-multiplayer.md#verificação) da versão em desenvolvimento. Conferir nomes e Miis na sala (#301). Testar o relay público fora da máquina local separadamente. Com cinco a doze instâncias, medir os efeitos da latência, da perda de pacotes e da reconexão.

## Desempenho e imagem

- **Memória de vídeo.** Repetir taças e voltar ao menu. Comparar memória em uso e reservada com blocos de tamanhos diferentes. Isolar a possível regressão em Thwomp Ruins no GP antes de mudar o padrão de `MK8_RELEASE_POOL_TEXTURES`. Ver o [registro de desempenho](log/performance.md).
- **PCs mais lentos.** Comparar Médio e Leve fora da UHD 620 e em CPUs de dois núcleos. Medir o relógio da corrida com e sem salto de quadros. Conferir quais cópias de tela no fim do quadro ainda são lidas. Na UHD 620 cada uma custou cerca de 1,3 ms.
- **Engasgos.** Comparar a primeira e a segunda corrida em Dolphin Shoals. Separar as pausas na preparação de shaders dos picos de 25 a 45 ms em áreas novas. Medir a espera da GPU ao sair.
- **Imagem.** Reproduzir a água piscando (#374), as falhas de luz e sombra e o brilho intermitente da placa do estádio. Comparar os mesmos trechos em corridas, replays e MKTV. [Registro gráfico](log/graphics.md)
- **Telas e GPUs.** Testar 4K em tela cheia e 32:9 em monitor físico, com e sem geração de quadros. Testar DLSS em RTX, FSR 4 em RDNA 4 e o modo solo sem DLC na RTX 4090 do relato. Confirmar as falhas de inicialização e de memória em GPUs integradas (#5, #11, #17), o aviso do Vulkan (#326) e uma corrida em Maxwell (#157, #234, #246). O requisito da versão pública continua sendo Vulkan 1.3.

## Controles, câmera e som

- Conferir o F1, a escolha de câmera e o enquadramento na batalha online e com três ou quatro jogadores locais. Incluir equipes e verificar se os comandos de seleção continuam funcionando depois da atribuição dos controles.
- Verificar controles duplicados com a Steam aberta, a vibração no drift roxo (#241), o HD Rumble do DualSense por USB e o movimento via DSU (#377). Repetir os testes de movimento com outros controles. [Testes de controles](log/controllers.md)
- Conferir o áudio em caixas 5.1 reais. Na mesma corrida, verificar imagem, velocidade do relógio, controle e persistência do save após reiniciar.

## Instalação e atualização

- Preparar o jogo no modo desktop e terminar uma corrida no modo de jogo do Steam Deck físico. Testar áudio, controles e recarga do save. Repetir a preparação em Linux imutável com Distrobox e no Debian 13 (#232, #258, #298). [Guia de Linux](LINUX.md)
- Atualizar uma versão publicada pelo launcher. Conferir a pasta de dados, o modo portátil, os perfis Mii, os saves e a importação do DLC do relato #257.

Para consultar versões anteriores, veja as [notas de versão](../releases/), o [registro técnico](log/README.md) ou o [roteiro histórico por versão](https://github.com/Vnnc1/MK8-online/blob/885a1a2784aa01d725b21f89523b5f692898f33d/docs/pt-BR/ROADMAP.md).

## Como ajudar

1. [Instale o launcher](../../README.pt-BR.md#download) e use arquivos do seu console.
2. Para testar em dois PCs, siga o [guia de salas](GUIDE.md#salas-steam-com-amigos). Informe o método de conexão e em qual tela o problema ocorreu.
3. Gere um [relatório](GUIDE.md#relatar-um-problema) em **Suporte → Gerar relatório** em cada PC afetado. Revise os arquivos antes de anexá-los à issue.
