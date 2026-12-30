# Registro técnico — CTGP e DLC

[Índice](README.md) · [English](../../en/log/ctgp-dlc.md)

## Salas privadas do CTGP

**29/12/2026 · MK8 4.0.1 · CTGP Deluxe 1.1.1 · versão de desenvolvimento.** [Como usar o launcher](../GUIDE.md#salas-privadas-do-ctgp)

**Copas novas.** Mario Kart Stadium e GPDX Omatsuri Circuit usam o número 27. Antes da correção, dois clientes com arquivos idênticos votaram em pistas diferentes. Um carregou `Gu_FirstCircuit` e o outro, `CTGP01` na mesma partida.

Em salas privadas com 16 copas novas, o jogo continua sorteando o vencedor. O voto de LAN da versão 4.0.1 conserva o número da pista e o bit de escolha aleatória em `+0x10`. Um campo livre em `+0x14` leva a posição do CTGP (1–64) com uma marca de identificação ao reunir e ordenar os votos. Cada cliente busca o vencedor pelo identificador de dez bytes em `+0x120` na tabela de 12 votos. Só usa a posição se ela corresponder ao número da pista. Uma escolha original, aleatória ou inválida limpa a variante anterior. A imagem de cada voto usa a mesma consulta por jogador. O tamanho do pacote de rede não muda.

O launcher confere o mapa da revisão 5 do importador, a configuração do DLC e os arquivos em disco. Bibliotecas antigas do jogo precisam de uma compilação completa para incluir os novos hooks de votação. A opção de substituir as copas do jogo base continua com 48 pistas do CTGP e o DLC desativado. Nas duas disposições, o launcher inclui na identidade do jogo um resumo dos caminhos ordenados e do conteúdo dos arquivos da sobreposição. Com o bloqueio da sessão adquirido, confere os arquivos novamente e suprime os demais mods de RomFS. Isso detecta divergências acidentais. Não impede trapaças em clientes modificados. Na LAN, o código privado dispensa a descoberta de salas e o STUN. Na Steam, o launcher solicita uma sala privada e omite o link de entrada no status. Esses dois caminhos dispensam os serviços públicos e o relay externo.

**Votos diferentes no mesmo PC Windows.** Ambos os clientes carregaram Mario Kart Stadium quando venceu Omatsuri e depois Omatsuri quando venceu Piranha Plant Pipeline. Com o DLC ativado, Sky-High Sundae e Piranha Plant Pipeline usaram o número 90. Os votos mostraram imagens distintas e ambos carregaram a pista vencedora do convidado, `CTGP64`. A regressão compilada cobre os dois resultados nas 64 posições, a escolha aleatória, votos inválidos e o caminho normal com os hooks desativados.

Com o launcher em modo de lançamento `b28e7cbba6af`, a candidata `db29919d120d`, DLC ativo, 100 cc e sem pilotos da CPU, duas instâncias entraram pelo formulário da LAN. Ambas terminaram três voltas de Omatsuri com a mesma classificação. Na votação seguinte, Mario Kart Stadium venceu Paris Promenade. Ambas carregaram `Gu_FirstCircuit` sem reiniciar. Divergências de mapa ou de configuração do DLC e uma alteração de arquivo de mesmo tamanho impediram a entrada. Alterar um arquivo após entrar impediu o início do jogo.

**Sem o Booster Course Pass.** Votar em Piranha Plant Pipeline desconectou os dois clientes antes do sorteio. Omatsuri funcionou com a mesma configuração de sala. As pistas CTGP49–64 normalmente usam números do DLC. Ao repetir o teste de Pipeline com um número do jogo base (31), os dois jogadores chegaram ao grid. Nas salas privadas sem o passe, apenas essas quatro últimas copas novas reutilizam os números das quatro primeiras. A posição no CTGP ainda distingue cada voto. O jogo continua verificando o acesso às próprias copas do DLC.

Com o DLC desativado no anfitrião e ausente no convidado, os dois chegaram a Pipeline pelo launcher (`CTGP64`, candidata `be8fda49e594`). Na `3f6e367679fa`, o anfitrião votou na CTGP01 e o convidado na CTGP49, ambas com o número 27. Os dois viram imagens distintas na votação e carregaram a vencedora, CTGP01. O teste compilado confere as duas possibilidades nos 16 números compartilhados.

**Tela de carregamento.** A votação mostrava as imagens certas, mas a lista de pilotos montava outro caminho a partir do número emprestado. A CTGP44 ainda exibia o nome Animal Crossing porque o jogo associa a primavera (64) à entrada do verão (52). Na candidata `3f6e367679fa`, os dois clientes mostraram RMX Rainbow Road 1, leram `ym_CoursePict_CTGP44_00^u.bntx` e carregaram `Course/CTGP44`. A lista mantém o número do jogo na tabela de texturas e muda apenas o nome do arquivo.

**Reteste com o launcher em modo de lançamento.** Na candidata `3f6e367679fa`, com o passe ativado, ambos terminaram as três voltas de Omatsuri em 100 cc sem pilotos da CPU. Os dois colocaram o convidado em primeiro e o anfitrião em segundo, voltaram à votação e iniciaram Paris Promenade (`Cnsw_11`) na mesma sessão. Os processos do Windows usaram saves separados e áudio silenciado. Com dois votos aleatórios, ambos iniciaram Hyrule Circuit. Na sala normal sem CTGP, os dois iniciaram Mario Kart Stadium.

**Dois computadores na mesma rede local, copas novas.** Em `ed47e1d7`, o anfitrião no Ubuntu (`50afe5b5ac8e`) votou em Mario Kart Stadium e o convidado no Windows (`3f6e367679fa`) votou em GPDX Omatsuri Circuit. O teste usou os mesmos 1.219 arquivos da sobreposição em cada PC, com o Booster Course Pass ativado, 100 cc, sem pilotos da CPU, comandos por roteiro, saves isolados e áudio silenciado.

Cada tela mostrou imagens distintas para as duas pistas de número 27. Omatsuri venceu. Ambos os clientes carregaram `CTGP01`, completaram três voltas e mostraram o anfitrião em primeiro (3 pontos) e o convidado em segundo (1 ponto). Na mesma sala, os dois iniciaram Mario Kart Stadium (`Gu_FirstCircuit`). O roteiro encerrou cada jogo ao atingir o quadro 27.000. O Windows chegou a esse limite primeiro. O Ubuntu exibiu 2618-0006 após a saída do convidado durante a segunda corrida. Ambos os processos terminaram com código 0.

**Convites privados pela Steam entre dois computadores.** Em `ed47e1d7`, duas contas amigas na Steam usaram Windows (`3f6e367679fa`) e Ubuntu (`f52e4fdda9aa`) na mesma rede doméstica. A sala ficou oculta na lista de amigos dos dois launchers. O teste aceitou cada convite pelo launcher após conferir o identificador da sala recebido pela Steam. Foram usadas as mesmas copas novas, o DLC e as configurações de corrida do teste em LAN. Os dois jogos rodaram com áudio silenciado e saves separados.

A biblioteca de jogos da Steam no Ubuntu não tinha uma `libsteam_api.so` compatível. O teste apontou `MK8_STEAM_DLL` para as bibliotecas Steamworks de 64 bits de um jogo instalado, uma para cada sistema. A conferência do pacote no Ubuntu levou cerca de 24 segundos com os arquivos na memória e mais de três minutos ao ler da área de troca. O limite de 150 segundos do roteiro interrompeu uma tentativa de criar a sala. Ampliamos a espera sem alterar as duas conferências dos arquivos.

O Windows hospedou a primeira corrida. O Ubuntu exibiu cartões distintos para Mario Kart Stadium, escolhido pelo anfitrião, e Omatsuri, escolhido pelo convidado. O estádio venceu e ambos carregaram `Gu_FirstCircuit`. Interrompemos essa corrida para sincronizar os comandos do roteiro.

Depois, o Ubuntu hospedou a sala e convidou a conta do Windows, que aparecia offline na lista de amigos. Os dois votaram em Omatsuri, carregaram `CTGP01`, completaram três voltas e classificaram o anfitrião em primeiro. A captura do Windows mostrou 3 pontos a 1. A do Ubuntu registrou a contagem em andamento. Os dois voltaram à votação, carregaram Omatsuri de novo na mesma sala e saíram com código 0. As 127 amostras colhidas com os dois jogos abertos mostraram os dois jogadores conectados pela Steam. O teste não cobriu redes diferentes, reconexão nem aceite pela sobreposição da Steam.

**Windows como anfitrião em LAN com rota por VPN.** O Windows anunciava o endereço do Wi-Fi, mas respondia por outro endereço na mesma porta. O convidado ignorava corretamente respostas de fora da lista do código da sala. No mesmo PC e na mesma porta, a resposta chegou pelo endereço correto ao vincular o socket ao endereço anunciado. O anfitrião padrão de uma sala privada do CTGP agora usa esse endereço. Endereços explícitos, salas comuns e Steam mantêm o comportamento anterior.

Em `d0e2a589`, o teste de regressão confere se o endereço do socket padrão da sala privada do CTGP coincide com o endereço no código da sala. O teste falhou com a vinculação anterior a todas as interfaces. Os dois anfitriões recusaram uma alteração que preservava o tamanho do arquivo de teste e trocaram pacotes nos dois sentidos com arquivos iguais. No Windows, a escolha explícita de todas as interfaces ainda reproduziu o endereço de origem incorreto. A comparação não exigiu mudanças no firewall ou na VPN.

Em seguida, o Windows hospedou Omatsuri com o Ubuntu como convidado. Com capturas a cada 120 quadros, o Ubuntu mostrou um erro de comunicação na chegada. Os dois launchers continuaram indicando conexão e ambos os jogos saíram com código 0. Com os mesmos launchers, builds do jogo e comandos, mas com capturas a cada 300 quadros, os dois chegaram ao resultado, classificaram o anfitrião em primeiro, votaram de novo e mostraram **2nd Race** na largada de Omatsuri. A velocidade estimada do jogo no Windows e no Ubuntu passou de 99% e 96% para 100% e 98%. As capturas e os tempos por si só não identificam a causa da desconexão.

No último teste, os dois PCs usaram o launcher atualizado e só começaram a capturar imagens na chegada. Com as mesmas builds do jogo e os mesmos comandos, ambos mostraram o placar de 3 a 1 e os dois jogadores na segunda largada. Na primeira pista, o Windows registrou média de 59,9 FPS e o Ubuntu de 59,5 FPS. Ambos estimaram 100% de velocidade do jogo. As 126 amostras com os dois jogos abertos mostraram dois jogadores em LAN com a Steam desativada.

Em um teste separado do launcher, cada anfitrião detectou a saída do convidado após cerca de 15 segundos. O convidado voltou com o mesmo código de LAN e trocou pacotes de teste nos dois sentidos. Cada retorno ocupou outra vaga. O teste cobriu um retorno à sala com cada anfitrião. A recuperação no meio de uma corrida ainda precisa de teste.

**Testes da substituição das copas do jogo base.**

Dois clientes isolados no mesmo PC Windows usaram a candidata `9da0c5b00f0e` em 100 cc, sem pilotos da CPU. Com votos diferentes, os dois carregaram GPDX Omatsuri Circuit, terminaram três voltas, mostraram o convidado em primeiro e o anfitrião em segundo, voltaram à votação e carregaram GP Snow Panic. O launcher recusou uma alteração de mesmo tamanho no arquivo de colisão, o pacote desativado de um lado e uma mudança entre a entrada na sala e o início do jogo. O pacote offline e o save do CTGP continuam disponíveis.

O launcher compilado em modo de lançamento (`a620986836e9`) repetiu a corrida pelos controles de rede local com uma importação separada para o convidado. Os 1.260 arquivos eram idênticos. O anfitrião usou **Jogar na sala** e o convidado usou **Iniciar jogo**. Os dois terminaram Omatsuri e voltaram à votação.

Com um voto aleatório e outro em GBA Lakeside Park, os dois carregaram Lakeside Park. Os pilotos do teste automatizado ficaram presos, então esse caso só confirma a escolha e o carregamento da pista. Com dois votos aleatórios, os dois clientes mostraram Vacay Bay e chegaram juntos ao grid de largada.

Antes da correção de LAN descrita acima, os convites do Windows expiraram com e sem o CTGP.

**Amigos pelo Rustendo (experimental).** O launcher permite a conexão a partir do jogo apenas com as 16 copas novas. Confere o mapa, calcula a identidade dos arquivos e da opção de DLC e desativa os outros mods de RomFS. Iniciar já conectado pularia a proteção dos tempos de Contra o Relógio. Em Amigos no 4.0.1, cada voto usa os 25 bits superiores da palavra livre para comparar o pacote e as chaves de dez bytes dos ocupantes. Os sete bits inferiores indicam uma pista adicional ou zero para pista original ou aleatória. Só uma votação completa e compatível pode selecionar a pista adicional. Se faltar um voto, mudar a lista de jogadores ou houver cliente incompatível ou pacote diferente, o jogo usa a original. Enquanto o Infinity não confirmar a separação por pacote, o launcher preserva o serviço padrão, mas oferece apenas o Rustendo com o CTGP. O jogo recusa o endereço do Infinity com o pacote de Amigos ativo. O pareamento público usa as páginas e pastas originais.

A conferência detecta diferenças acidentais. Não autentica uma build nem garante acordo entre clientes que recebem pacotes de rede diferentes. Dois jogos isolados no Windows usaram um relay local e um executável de teste (`7d3491559f99`) que simulou a entrada em Amigos. Identificadores de teste iguais carregaram GPDX Omatsuri Circuit. Ao trocar o último dígito de um cliente ou remover sua sobreposição do CTGP, os dois carregaram Mario Kart Stadium. Cada cliente com CTGP exibiu um único aviso nessa votação.

Os testes do launcher simulam os serviços localmente. O jogo no Windows (`548a82525adb`, launcher `480e57497d2c`) bloqueou Fantasmas online e depois pediu a escolha do servidor pelo menu principal na mesma sessão. O retorno ao pareamento público podia reutilizar a miniatura do voto de um amigo no CTGP. O runtime atualizado (`dd58d014ae79`) limpa a escolha ao voltar às páginas originais. Os testes compilados cobrem essa transição, as 64 opções com e sem DLC, uma votação com 12 lugares e uma saída.

**Segunda votação na mesma sala.** Após três voltas em Omatsuri, os dois jogadores escolheram a pista de novo. O jogo limpou as chaves dos jogadores nas linhas vazias, mas manteve as escolhas anteriores. Os dois clientes interpretaram esses dados como incompatibilidade e carregaram Mario Kart Stadium. Em `e0785e30`, uma linha sem chave de jogador não conta como voto e não pode vencer. Com os mesmos comandos, dois clientes no Windows sem áudio (executável de teste `019f8fa798ab`, candidato `75e8333aa838`) terminaram com o mesmo placar de 3 a 1, escolheram Omatsuri de novo e largaram nela pela segunda vez. O teste usou a mesma simulação local.

**Opções de diagnóstico.** Ao iniciar o launcher com `MK8_CUPS_RELOCATE=0` ou `MK8_CUPS_PREVIEW`, era possível mudar o mapeamento após a verificação do pacote. O supervisor do jogo remove essas opções nas salas privadas do CTGP e nas partidas que permitem conexão aos Amigos do Rustendo. O início explicitamente offline mantém as duas. O teste do Windows verifica o ambiente recebido pelo programa que simula o jogo.

**Recordes locais sem o DLC.** Antes, iniciar o jogo com a opção Amigos disponível atribuía os IDs das 16 primeiras pistas às CTGP49–64 mesmo antes de conectar. A CTGP49, por exemplo, usava o 27 da CTGP01. Agora a troca só vale durante a sessão online. A verificação compilada do 4.0.1 cobre os 16 IDs originais antes e depois de duas conexões, inclusive o 98 de DS Rainbow Road, e a reconstrução da tabela durante a sessão. Também é possível abrir o Contrarrelógio local ao iniciar manualmente uma partida em LAN ou pela Steam. O teste compilado reproduziu a CTGP49 usando o ID 27 em vez do 75. As 16 pistas mantêm seus IDs originais no Contrarrelógio mesmo após reconstruir a tabela. Os IDs de multijogador voltam no menu principal. No Windows, o Contrarrelógio sem o DLC (host `1ad7f2c3abfa`) carregou a CTGP49 da 13ª copa extra com o ID 75.

### Amigos em um servidor local do Rustendo

**Senha automática nas salas do CTGP (`1117069e`).** No MK8 4.0.1 com Rustendo, o anfitrião com CTGP define `user_password_enabled` e `user_password` ao criar a sala (109/38). Ao entrar (109/39), cada convidado envia o valor calculado no próprio PC. Ambos usam os 15 primeiros dígitos hexadecimais da identidade do pacote calculada pelo launcher. Ela inclui o mapeamento verificado do CTGP Deluxe 1.1.1 (revisão 5, 16 copas novas), os caminhos e o conteúdo dos arquivos e a opção de DLC. A senha verifica a compatibilidade. Qualquer pessoa com o mesmo pacote pode calcular o valor. O ID de cinco dígitos e a verificação na votação continuam iguais.

A unidade verificada `main_238.c` chama os serializadores originais do NEX em `0x7000b05458` e `0x7000b05644` com o gravador em x0 e o pedido em x1. Na criação, a sessão começa em +0x10, com a senha em +0xf8 e o indicador em +0x124 a partir da sessão. Na entrada, a senha fica em +0x38 a partir do pedido. O hook aceita apenas o buffer interno esperado de 16 bytes, vazio ou já preenchido com o mesmo valor. Uma estrutura inesperada interrompe a escrita. Bibliotecas antigas do jogo exigem nova preparação para usar o CTGP em Amigos.

No [servidor local](../THIRD_PARTY.md#servidor-local-do-rustendo) em `03a72bc9`, usamos o launcher `480e57497d2c`, a build `4527d2acb648`, o host de teste `059ad0ffc4cd` e o guest `ebcbc30fb79d`. Três clientes sem áudio em um PC com Windows usaram endereços locais distintos e a busca por ID em **Amigos**. Dois jogadores entraram pelo ID sem digitar outra senha, carregaram GPDX Omatsuri Circuit (`CTGP01`) e terminaram três voltas com o mesmo placar de 3 a 1. O mesmo anfitrião já havia recusado um convidado com o DLC desativado. Com CTGP desligado nos dois clientes, ambos terminaram Mario Kart Stadium com o mesmo placar de 3 a 1.

Um convidado com um arquivo de 45 bytes alterado em `CTGP64` e outro sem CTGP encontraram a sala pelo ID. O Rustendo recusou os dois em 109/39 com `PASSWORD_MISMATCH` (`0x800300D5`), antes da entrada. O jogo agora mostra o erro original `2618-0545` com um lembrete para conferir o CTGP e o DLC. O host compilado sem os adaptadores de teste (`3979ee295dd9`) carregou os três módulos do jogo.

**Entrada entre corridas (`a1cef90c`).** Só com a senha, um espectador com o mesmo pacote perdeu a votação e carregou Mario Kart Stadium no lugar de GPDX Omatsuri Circuit (host de teste `d1859bbbbcb2`). Agora o anfitrião espera o MK8 4.0.1 fixar a lista de participantes na roleta (`main+0x84955c`, campo `+0x193` da sala). A roleta pode aparecer enquanto outros jogadores ainda escolhem a pista. Quando sai o resultado da votação, só o anfitrião de uma sala do CTGP em Amigos no Rustendo chama `CloseParticipation` (109/1). A sala fica fechada até o fim dos resultados. Entre corridas o anfitrião chama `OpenParticipation` (109/2) quando a seleção de pistas já está ativa e a lista de jogadores voltou. Depois da premiação o próprio MK8 reabre a sala. No controle de quatro corridas sem CTGP, o anfitrião enviou um único 109/2 ao voltar à sala de Amigos. Iniciar uma segunda operação nessa transição desconectou o anfitrião em uma build de teste anterior.

O runtime usa as operações assíncronas do jogo em `main+0x999784` e `main+0x9996a8`. Confere a sessão, o anfitrião, o ID da sala e o estado da operação, aguarda a liberação do pedido anterior e tenta novamente após dois segundos em caso de falha. O envio ainda depende da confirmação do servidor. Fechar a sala não retira quem já entrou. A senha e a verificação na votação continuam valendo.

Três clientes sem áudio no mesmo PC com Windows usaram a busca por ID em **Amigos** no servidor local em `03a72bc9`, com as mesmas 16 copas novas, DLC ativo, 100 cc e sem pilotos controlados pela CPU. Na build de teste com host `f31ebb3922fd`, o Rustendo recusou o terceiro jogador duas vezes durante Omatsuri (`SESSION_CLOSED`, `0x800300DB`). Aceitou a mesma conexão e o mesmo ID de sala 12 segundos após a reabertura. O campo do ID volta a receber o foco a cada tentativa.

Na versão corrigida do host `56b8f82373c4`, dois jogadores iniciaram a série de 200 cc em Omatsuri. O servidor recusou a entrada do terceiro cliente durante essa corrida. Ele entrou com o mesmo ID após os resultados e correu em Mario Kart Stadium, Moo Moo Mountain e Tour Paris Promenade. O servidor registrou quatro fechamentos e quatro reaberturas. Os três jogos mostraram a mesma pontuação final (10, 10, 5) e voltaram à mesma sala. Um convidado saiu e entrou de novo pelo mesmo ID. Em uma tentativa, deixar o campo do ID aberto por mais de um minuto exigiu reconectar ao menu Amigos para tentar de novo.

Outra partida de 200 cc sem as sondas de jogo (host `fd362c33917a`, só com comandos programados e adaptadores de rede local em loopback) confirmou `SESSION_CLOSED` tanto no meio da corrida como na tela de resultados. O Rustendo aceitou a mesma conexão 11 segundos após a reabertura. Os três clientes carregaram Omatsuri após uma votação dividida entre Omatsuri e Mario Kart Stadium. O host sem adaptações de teste (`e480aa967441`) carregou os três módulos do jogo. Os testes foram locais, em um PC.

**Desconexões em 30/12/2026.** Três clientes separados no mesmo PC com Windows usaram o ID da sala, 100 cc, DLC ativo e nenhum piloto de CPU. Fechamos o jogo do último colocado na primeira volta. Tanto em Mario Kart Stadium sem CTGP (executável de teste `56b8f82373c4`) como em Omatsuri (`5c3d6c83880f`), aquele kart terminou em primeiro. Os dois clientes restantes mostraram 4–2–1 e dois jogadores para a votação seguinte. A lista da corrida manteve as três vagas iniciais. Os testes não determinam quem controlou o kart. Mantivemos a pontuação. Em outra prova de Omatsuri, a saída do anfitrião encerrou a sessão dos dois convidados. Esses testes usaram o servidor local, sem comparação com o console.

**Windows e Ubuntu, Rustendo local.** O anfitrião no Ubuntu (`cb9a4c77022b`) e o convidado no Windows (`be786903d3a9`) usaram duas contas em um servidor isolado na revisão `03a72bc9`. Jogaram a versão 4.0.1 com CTGP Deluxe 1.1.1 em 16 copas novas, DLC ativo, 200 cc, itens normais e sem pilotos de CPU. Entraram pelo ID da sala em Amigos. Ambos exibiram a mesma pontuação após Omatsuri (3–1), Mario Kart Stadium (6–2), Tokyo Blur (9–3) e SNES Mario Circuit 3 (12–4). As duas primeiras pistas usam o número 27. A opção aleatória venceu o último sorteio. O servidor aceitou quatro pares de pedidos de fechamento e reabertura, inclusive na volta à sala após a premiação.

Com os dois endereços dos jogadores também usados nas verificações de NAT, o Rustendo autorizou a entrada, mas os jogos só trocaram sondas de 84 bytes. O erro `2618-0513` ocorreu com e sem CTGP. Os adaptadores de teste deram às verificações de NAT dois endereços separados e as encaminharam aos serviços locais, mantendo os endereços da LAN para os jogadores. Não foi preciso mudar o servidor, a votação nem o código de rede distribuído. O teste não cobre o Rustendo público nem duas conexões de internet separadas.

Na última página, os dois PCs carregaram GCN Mushroom Bridge (`CTGP61`, pista 87), primeiro com votos diferentes e depois com os dois pilotos escolhendo essa pista. As corridas com comandos programados em 100, 150 e 200 cc não terminaram. Um kart ficou preso na barreira antes da desconexão, em voltas diferentes a cada tentativa. Na primeira, os PCs ainda trocavam cerca de 60 datagramas por segundo antes de enviarem 50/1 (EndParticipation) com 47 ms de diferença. A escolha da pista foi confirmada. Falta completar uma corrida com pilotos humanos.

Com o CTGP desativado nos dois PCs, a corrida em Mario Kart Stadium terminou em 3–1 sem pedidos de fechamento ou reabertura do CTGP. Na revanche, o kart do Windows manteve o freio e o acelerador pressionados enquanto o do Ubuntu continuou a corrida. Ambos perderam a conexão após cerca de 18 segundos. Havia tráfego nos dois sentidos até os clientes enviarem 50/1 com 35 ms de diferença. O avanço lento reproduz o sintoma sem o CTGP, mas não identifica a causa exata em Mushroom Bridge.

#### Antes das senhas automáticas

O teste do MK8 4.0.1 usou o [servidor local](../THIRD_PARTY.md#servidor-local-do-rustendo) em `03a72bc9`, o launcher `480e57497d2c`, o candidato `75e8333aa838` e o guest `acd07413f3fc`. Três clientes no mesmo PC com Windows usaram contas de teste e áudio desativado. O host de teste (`1ca5f22affae`) forneceu comandos de controle e teclado e endereços locais distintos. Os jogos usaram o próprio menu **Jogar on-line → Amigos**, o serviço de salas e os votos reais. O anfitrião exibiu o ID de cinco dígitos. A busca pelo ID funcionou mesmo com o botão de entrada desativado no cartão do amigo.

Com um só endereço, a entrada falhou com `2618-0583` tanto com o CTGP ativado quanto desativado. O servidor guarda uma única porta UDP observada recentemente por IP. Os clientes conseguiram se conectar ao usar endereços locais distintos. O teste não determina o comportamento de dois PCs atrás do mesmo roteador. Com o CTGP desativado, ambos completaram três voltas em Mario Kart Stadium com o mesmo placar de 3 a 1.

Em 100 cc, com DLC e 16 copas novas, dois jogadores completaram três voltas em GPDX Omatsuri Circuit (`CTGP01`) com o mesmo placar de 3 a 1. Na corrida seguinte, o terceiro cliente entrou pelo ID na segunda volta de Mario Kart Stadium e assistiu à corrida. Na votação, escolheu Omatsuri e os outros dois escolheram Moo Moo Mountain. Os três carregaram a pista vencedora (`CTGP49`) e terminaram a corrida. O recém-chegado venceu.

Com os mesmos arquivos, um jogador que entrou na segunda volta de Omatsuri viu Mario Kart Stadium (`Gu_FirstCircuit`) enquanto os pilotos continuaram em `CTGP01`. O espectador não pôde pilotar nessa corrida. Após a votação seguinte, os três carregaram `CTGP49`, completaram as três voltas e mostraram a mesma classificação. O recém-chegado venceu.

**Pacotes diferentes.** O host de diagnóstico (`4b76f89939da`) registrou votos, escolha da pista vencedora e carregamento. Só o pacote do último jogador diferia. Substituímos um arquivo de mapa de `CTGP64` por outro de `CTGP63`, ambos com 45 bytes. Conferimos que os outros 1.218 arquivos e o manifesto eram idênticos. Esse jogador conseguiu entrar e assistir à corrida em Wario’s Gold Mine. Na votação seguinte, venceu sua escolha de Omatsuri. Cada cliente mostrou um aviso e os três carregaram Mario Kart Stadium (`27`, sem pista adicional). Os três terminaram e mostraram a mesma classificação, com 5, 4 e 2 pontos.

Quando o jogador com o arquivo diferente entrou na segunda volta de Omatsuri, os dois pilotos já tinham associado a pista 27 à posição adicional 0. O espectador carregou 27 sem passar pelas funções de votação e de escolha da pista vencedora. Sem uma posição selecionada, `mk8_course_folder` manteve a pasta original. Rome Avanti venceu a votação seguinte. Os três chegaram ao grid de largada. O aviso apareceu apenas para quem votou em uma pista do CTGP.

**Saída após uma incompatibilidade.** Com os três na sala antes da votação, todos escolheram Omatsuri. Os dois com arquivos iguais viram duas miniaturas de Omatsuri e o outro viu uma. Os três receberam o aviso e correram em Mario Kart Stadium. Fechamos o jogo do participante com o pacote diferente na primeira volta. Os dois restantes ainda viram esse piloto em primeiro com quatro pontos no resultado. A votação seguinte contou dois jogadores. Ambos escolheram e carregaram Omatsuri sem recriar a sala. Após três voltas, ambos mostraram 5 a 2, sem o piloto que saiu. Os pontos dos dois jogadores na primeira corrida continuaram valendo.

**Configuração do CTGP e do DLC.** Com o CTGP desativado no convidado, o anfitrião votou em Omatsuri e viu o aviso. Venceu o voto do convidado em Mario Kart Stadium. Ambos chegaram ao grid dessa pista. Esse sorteio por si só não mostra o que ocorreria se Omatsuri vencesse. Depois, ativamos o CTGP nos dois clientes, conferimos os 1.219 arquivos e desativamos o DLC só no convidado. Os dois escolheram Omatsuri. Cada um recebeu um aviso e carregou Mario Kart Stadium sem selecionar uma pista adicional.

Com o DLC desativado nos dois clientes, os jogadores escolheram Moo Moo Mountain. Os dois associaram o número 27 à posição adicional 48 (`CTGP49`), completaram três voltas sem aviso e mostraram o mesmo placar de 3 a 1. Com o DLC ativado, a mesma pista usava o número 75.

**Bloqueio de entrada.** O servidor local não registrou pedidos para bloquear ou reabrir a entrada durante essas corridas em Amigos. Em um teste separado do servidor do Rustendo com as regras do MK8, o anfitrião conseguiu bloquear a entrada e o convidado não. O terceiro jogador ainda encontrou a sala com o ID de cinco dígitos, mas a tentativa de entrar diretamente retornou `SESSION_CLOSED`. A sala manteve os dois pilotos. Depois que o anfitrião reabriu a entrada, o mesmo código permitiu a entrada do terceiro. O teste cobriu apenas as chamadas do servidor. O pareamento automático usa outras regras.

Em uma tentativa, um convidado deixou aberta a tela de digitação do ID e recebeu um erro de comunicação antes que o servidor registrasse a busca pela sala. Reiniciar o convidado e digitar logo o mesmo ID funcionou. A causa ainda não foi confirmada. Estes testes usaram um servidor local e um único PC com Windows. Faltam testes em redes distintas, nos serviços públicos do Rustendo e do Infinity e uma comparação com o console original.

## Resultados do Grand Prix do CTGP (#511) — 28/12/2026

Ao mostrar os resultados, o jogo recarrega uma das corridas antes de voltar a `Gu_Menu`. No relato da 0.9.2 no Linux, a pista 54 carregou Wild Woods em vez de CTGP43 logo antes da falha. Após a 0.9.3, a #490 passou a permitir a repetição do pódio para pistas com o prefixo `TK` na pasta. Agora a copa escolhida no Grand Prix continua ativa para a repetição após a quarta corrida, qualquer que seja o prefixo. A volta ao menu desfaz a seleção para que as corridas aleatórias de VS usem as pastas originais.

No Windows com GPU Intel, MK8 4.0.1 a 200 cc, o teste usou os IDs da copa 11 (61, 62, 54, 64) com CTGP41 nas quatro posições para repetir o percurso. No controle da 0.9.3, a repetição da pista 62 carregou Cheese Land. Com a correção, a repetição da pista 61 carregou CTGP41 e o jogo voltou ao menu.

Com as pastas originais do CTGP, a copa 1 repetiu a pista 19 em `Course/CTGP03` e permitiu iniciar outro Grand Prix. A copa 11 carregou de CTGP41 a CTGP44 na ordem esperada. Em DK Pass, o jogo avançou ao atingir o limite de tempo. Ao mostrar os resultados, repetiu a pista 61 em `Course/CTGP41` e voltou a `Gu_Menu`. Nenhuma das duas execuções escolheu a pista 54 para a repetição. A regressão compilada verifica as quatro escolhas, inclusive a 54 em CTGP43, no Windows e no Linux. A falha de execução relatada no Linux não se repetiu localmente.

## Pistas e arenas extras

**24/12/2026 · 4.0.1 · versão de desenvolvimento.** [Como usar o launcher](../GUIDE.md#pistas-e-arenas-extras) · [Créditos do pacote de teste](../THIRD_PARTY.md#gamebanana)

Um mod de RomFS ativo no modo **Pistas extras** acrescenta pistas ao Grand Prix, ao VS e à Batalha offline. O launcher prepara apenas os arquivos selecionados em `derived/tracks/current`. Cada pista ou arena tem uma pasta própria e usa os arquivos originais da vaga quando faltam arquivos no mod. A lista `MapObjResList` do mapa limita as substituições de objetos originais à pista em uso. Alterações globais de interface, patches de código e outras substituições do pacote ficam de fora.

O save acompanha a ordem das pistas. Uma copa parcial com nome em qualquer idioma do launcher mantém as vagas originais em todos os idiomas. Se o novo manifesto do cache passar de 4 MiB, a preparação para antes de substituir o último cache válido.

**Water Park T · Pauline Cup · 24/12/2026.** Ao buscar o objeto 140 (`TTP_DashKanaami`), o jogo tentou ler o endereço `0x4` em `f_70007fa034`. Começar diretamente em Water Park T reproduziu a mesma falha no Windows que a troca de Roulette Road para essa pista. Incluir a definição ausente evitou a falha, mas a rampa continuou invisível até o jogo conseguir listar seus arquivos em `MapObj`.

O launcher lê a lista `MapObjIdList` e os objetos posicionados em `Obj`. Ele acrescenta apenas os IDs ausentes a uma cópia privada de `Data/objflow.byaml` do jogo e prepara as novas pastas de recursos para a leitura na inicialização. O launcher interrompe a preparação se faltar uma definição ou um modelo, se duas definições do mesmo ID novo forem incompatíveis ou se houver conflito entre arquivos. As quatro pistas usam 34 dos 47 objetos novos do pacote. As 1.151 entradas originais e o ID do save do conjunto de pistas permaneceram intactos.

O launcher do Windows refez o cache existente. Uma sessão de VS offline concluiu Roulette Road e Water Park T nessa ordem. No Ubuntu, o teste abriu cada pista separadamente, concluiu a Pauline Cup no Grand Prix e iniciou a copa de novo. Os testes usaram os arquivos de RomFS do pacote, sem som e sem os patches de código.

**Roulette Road v1.0.** O jogo carrega antecipadamente a pasta `Course/<vaga>` e suas subpastas. Ele carregava 49,2 MiB de objetos ali e depois os solicitava de novo. No Windows, faltou espaço em `CourseResource` para o céu. Em uma das partidas, uma alocação posterior de 48 bytes falhou e o jogo tentou gravar no endereço `0x8`.

Agora o jogo lê o cenário, os modelos dos itens e os ícones das copas sob demanda em `CourseAssets/<vaga>`. O launcher refaz o cache e mantém o save do conjunto de pistas. O pacote contém as duas faixas de música e quatro bancos de som de objetos. A introdução usa o banco original de Electrodrome.

O launcher do Windows refez o cache e manteve o ID do save. Na mesma sessão de VS offline, o teste concluiu Great ? Block Ruins e Electrodrome e entrou em Roulette Road com o céu visível. Outro teste abriu a primeira pista do CTGP com 41 copas extras. O Ubuntu também exibiu o céu e carregou uma arena de Batalha com um modelo próprio e quatro arquivos de colisão.

- A tabela da versão 4.0.1 tem 24 copas de corrida e uma entrada de Batalha. Cabem mais 48 copas em quatro páginas, incluindo 16 do CTGP. Animal Crossing mantém as quatro estações em uma vaga. A tela de Batalha usa os oito IDs originais na ordem de exibição e aceita mais oito páginas.
- Os recordes e fantasmas da equipe no Contra o relógio usam os IDs das pistas originais. Por isso as páginas extras ficam ocultas nesse modo. Cada conjunto de pistas recebe um save separado, copiado uma vez do save normal. A chave inclui os IDs em ordem e os dados de mapa e colisão. Renomear uma pista mantém o save.
- No Windows, o carregamento de 160 miniaturas esgotava a memória de `UIHeap_MenuSub` na tela de título. Com 256 miniaturas, faltou espaço também nas áreas de memória superiores. Ativar 5 a 8 jogadores revelou outro limite em `UIHeap_Menu`. O jogo agora reserva o tamanho das imagens extras e o aumento de `menu.sarc`, arredondados para cima em blocos de 4 KiB, nas áreas correspondentes e nas que as contêm. Os menus originais mantêm os tamanhos anteriores.
- O launcher verifica se a biblioteca do jogo inclui cinco funções. Atualizar só o runtime de uma versão antiga mantém as pistas extras desativadas.

**Testes locais no Windows e no Ubuntu.** O launcher iniciou o jogo nos dois sistemas. No total, os testes chegaram à largada nas 96 pistas e ao início da partida nas oito arenas de SitBar. As 48 vagas do jogo base foram testadas no Ubuntu com o DLC desativado. As 48 vagas do DLC e as oito arenas foram testadas no Windows com o DLC ativado.

- No Windows, a 1-Up Cup em 200 cc passou pelas quatro corridas, pelo resultado, pelo pódio e por uma nova largada. No VS, Windmill Isle abriu nas quatro estações. Os testes com quatro e oito jogadores simulados chegaram à pista Mario Circuit. CTGP e SitBar dividiram uma página em uma configuração com 40 copas extras.
- Um teste de capacidade repetiu pacotes até preencher 48 copas e oito páginas de Batalha. Com 256 miniaturas, os dois sistemas chegaram à última pista e à última arena. No Windows, as oito telas foram atualizadas durante a corrida.
- Os dois sistemas cobriram juntos os cinco modos de Batalha. Ao cancelar uma seleção e escolher Aleatório, o jogo abriu uma arena original. Uma partida de um minuto em Jingle Battle terminou e reiniciou. Uma captura de um trecho submerso mostrou uma borda ciano que não reapareceu no segundo teste.

Os testes automáticos usaram comandos programados, áudio mudo, saves isolados e a parte de pistas do pacote de SitBar. Um teste manual separado confirmou as músicas, as mudanças na última volta e os sons de abertura nas pistas testadas. A abertura ainda pode usar o banco de sons da pista original. Não houve teste de partidas online nem comparação lado a lado com o console. `gameplay_verified=false`.

**Conflitos com substituições.** Os dois leitores de RomFS davam prioridade à substituição comum sobre os arquivos gerados `UI/cmn/menu.sarc` e `Data/objflow.byaml`. Agora o launcher impede a partida se uma substituição ocultar algum desses arquivos. Com pistas extras ativas, reiniciar pelo menu mantém os arquivos verificados até reabrir o jogo pelo launcher.

## Booster Course Pass após a importação (#455)

Na versão 0.9.0, o importador gravava `enabled: false` na primeira importação. Na versão 0.9.1, uma importação explícita ativa o pacote, inclusive ao verificar uma instalação existente, reparar ou reinstalar. Uma atualização da build sem pacote selecionado apenas reassocia os arquivos e mantém a preferência. Se a gravação da preferência falhar, o importador restaura o manifesto e os arquivos anteriores.

Os testes com pacotes sintéticos cobriram esses caminhos no Windows e no Ubuntu. No Windows, os testes de navegador conferiram o interruptor após a reinstalação e a desativação manual. O campo de arquivo opcional ainda pode ficar vazio após reiniciar. Veja [onde conferir a instalação](../GUIDE.md#dlc-booster-course-pass).

## O que havia no Booster Course Pass recusado (#225, #257) — 20/12/2026

Dois relatores têm o mesmo pacote: uma NCA cnmt (712be827…) e uma NCA de conteúdo de 101.376 bytes (9bad1349…). A ferramenta nativa aceita os metadados como v65536, mas a RomFS extraída não corresponde ao `contents.dat` verificado. A importação continua recusando o pacote, então o jogo fica idêntico à edição verificada. Quando a RomFS extraída não passa no perfil, o log agora lista cada arquivo extraído com tamanho e SHA-256, marcado como igual, diferente ou fora do perfil. Conteúdo e chaves nunca são exibidos. Assim o próximo relatório distingue outra edição de uma cópia danificada. O `tests/test_dlc.py` confere as linhas para um `contents.dat` curto e outro do mesmo tamanho.

## Validação do Booster Course Pass (#225) — 14/12/2026

O registro mais recente de #225 chega à validação de contents.dat após reconhecer o pacote reempacotado. A mensagem anterior podia indicar tamanho ou hash divergente. O novo detalhe distingue os dois sem exibir conteúdo nem chaves. Ambas as falhas preservam a instalação e a candidata anteriores. A importação e a reinstalação do pacote verificado passaram em uma cópia isolada. Os testes no Chromium verificaram as mensagens em inglês, espanhol e português brasileiro, inclusive a orientação sobre a versão v65536. O pacote do relator não estava disponível.

## DLC reempacotada com NCAs de outros tamanhos (#257, #225, #250, #185)

O `dlc.log` da #257 (0.6.5) mostra um pacote com o ticket do Booster Course Pass e dois NCAs, `712be8….cnmt.nca` e `9bad13….nca`. Nenhum deles tinha os tamanhos fixados (114.688 e 3.584 bytes). O importador só repassava à ferramenta nativa os NCAs desse tamanho, embora a ferramenta já identifique o conteúdo pelo cabeçalho e pelo cnmt.

O comportamento padrão continua igual. Quando os tamanhos não batem e o pacote não traz apenas tickets de outros títulos, o importador agora repassa todos os NCA/NCZ de até 64 MiB, no máximo 16. A ferramenta escolhe o conteúdo pelo cabeçalho e exige v65536. Os arquivos extraídos do RomFS continuam fixados por hash. A listagem do pacote no log passou a mostrar o tamanho de cada membro. As mensagens da ferramenta, como a versão do cnmt encontrada ou quantos NCAs casaram, também entram no `dlc.log`. Um pacote com só o ticket do jogo ou da atualização continua recebendo o aviso para escolher a DLC. Teste: `test_dlc` (13) e `test_import_mk8`. Falta repetir com o pacote real de um relator.

## Desativar arquivos danificados do Booster Course Pass

Na base Windows da 0.7.0 em `40defe28`, alterar um byte de uma instalação isolada do Booster Course Pass desabilitava a opção na interface. O launcher recusava desativar o DLC e impedia a abertura do jogo base mesmo com a preferência desativada.

O launcher agora permite desativar o DLC danificado. A verificação de inicialização continua conferindo os arquivos do jogo base e exige os hashes do DLC quando o pacote está ativo. Com a mesma cópia danificada, o launcher recusou abrir com o DLC ativo e recusou reativá-lo depois da desativação. O jogo base com o DLC desativado e a instalação com o DLC restaurado chegaram ao menu principal e encerraram normalmente. O runtime só montou o DLC após a restauração, e os saves de origem permaneceram intactos.

O launcher combinado Windows 0.7.0-preview.1 repetiu o teste em **Jogar → Conteúdo adicional** e **Iniciar offline**, com o runtime 4.0.1 da prévia. A opção salvou a preferência desativada após a falha e permitiu reativar o DLC depois do reparo. As duas sessões chegaram ao menu principal e terminaram normalmente. O launcher, o manifesto do runtime, as configurações, os arquivos do DLC e os saves da prévia ativa foram preservados.

## Inicialização com menu personalizado do CTGP antes de instalar as ferramentas (#259)

Uma atualização do launcher pode selecionar uma nova pasta de ferramentas enquanto a build e o pacote CTGP instalado continuam válidos. Se faltar o executável Python que combina os layouts, o jogo solo e as salas Steam abrem com o próprio menu do CTGP. Use F1 para acessar as configurações. Execute **Instalar → Ferramentas** no novo launcher para restaurar o menu da chave inglesa. Uma falha do script depois de iniciar ainda impede a abertura do jogo.

## Entrada ausente do Booster Course Pass

Se o importador não encontrar o conteúdo obrigatório do Booster Course Pass, inclusive após buscar entradas equivalentes em pacotes reempacotados, o log da importação e o ZIP de suporte incluem a contagem de nomes NCA/NCZ padrão no pacote e listam até 32 deles. A lista exclui tickets, chaves e o conteúdo dos arquivos. Isso ajuda a investigar a entrada ausente em #225, #250, #251 e #257.

## Disposição padrão das copas no launcher Windows 0.6.4

Na primeira importação, o launcher seleciona 16 copas adicionais para as 64 pistas do CTGP. A prévia mostra 12 copas do jogo base, 12 da DLC opcional e 16 do CTGP. As outras disposições ficam disponíveis antes de importar. Ao reabrir um pacote instalado, o launcher lê a disposição do manifesto, inclusive a disposição do jogo base nos manifestos antigos.

## Crash ao abrir o menu principal com CTGP e configurações nativas na 0.4.0

O relatório de 19/11 registra uma build concluída em 65,1 s e o pré-teste Vulkan concluído. Com CTGP Deluxe, Booster Course Pass, recursos Mii e menu nativo ativos, a criação do menu principal terminou em acesso nulo na função guest `f_7000732a30` (exceção `0xc0000005`, saída do processo `0xc0000409`). O runtime publicado reproduziu a mesma falha no mesmo ponto com uma cópia dos saves. Nos controles, tanto CTGP com o menu nativo desligado quanto o menu nativo sem CTGP passaram pela abertura.

A preparação da 0.4.0 acrescentava os componentes das configurações ao layout compartilhado `cm_Page_Dummy`. A correção na `fix-chore` mantém esse recurso original e deriva uma página exclusiva para o seletor. Com os mesmos executáveis e os layouts regenerados, CTGP e o DLC ativos, o botão da chave e F1 abriram o seletor em duas sessões isoladas. Foi possível fechar, salvar e voltar ao menu; ambas terminaram com código 0. Uma tentativa separada parou no início com a notificação SDL `0x406d1388`, antes de carregar o menu; o reteste de F1 completou. Esta investigação cobre a abertura do menu.

Com o jogo base e os layouts corrigidos, F1 também abriu e fechou o menu com saída 0. Passaram 24 testes de configurações e 14 de CTGP, incluindo o teste das texturas dos ícones das copas executado com o arquivo local do MK8 4.0.1.

No instalador original da 0.4.0, **Configurações → desmarcar “Ativar o menu nativo de configurações”** permite manter o CTGP ligado. A correção depende de regenerar os layouts privados com a ferramenta atualizada.

## Importação de DLC em NSP combinado — #36

Quatro testes de navegador do módulo DLC também aprovados com o launcher debug existente e o Python de desenvolvimento (a primeira tentativa no Python empacotado não iniciou por ausência de Playwright). Eles verificam controles/estados/API da interface; não exercem descriptografia de pacote comercial.

O importador recusava um pacote com o par de NCAs verificado sempre que existisse qualquer NCA adicional. Agora exige a presença dos dois nomes fixados e extrai apenas esses arquivos, conferindo os mesmos tamanhos e hashes. Seleciona somente o ticket com prefixo do título DLC; zero ou múltiplos tickets correspondentes continuam sendo erro. Outros conteúdos/tickets ficam no pacote, sem extração. A validação LibHac e os hashes do RomFS permanecem obrigatórios. Não habilita versões desconhecidas, DLC comprimido ou bypass de integridade.

Regressão com NSP autoral combinado falhou no código anterior e passou após a mudança. Onze testes de DLC aprovados, incluindo pacote independente, conteúdo ausente/adulterado, ticket ausente/ambíguo, preservação de configuração/backup e seis casos do serviço nativo. Teste de importação usa extrator simulado e arquivos autorais; não valida pacote comercial combinado. Nenhum arquivo privado foi importado/reinstalado. #36 continua sem metadados do pacote do relator, portanto esta correção de compatibilidade não encerra o relato. Sem mudança de runtime/Rust ou novo setup.

## Desempenho CTGP e seleção local — 16/11/2026

Investigação do relatório privado `mk8-report-1794858711.zip`, com reprodução em Luigi Circuit (CTGP29) e Koopa Troopa Beach (CTGP21). O relatório registra 18–40 FPS e pausas de até 1,76 s na entrada de CTGP29, junto de centenas de compilações de shaders, seguidas de trechos a 60 FPS. Não demonstra sozinho vazamento de VRAM nem identifica um crash novo. Testes usam cópias de saves/configurações/cache, uma única instância e o guest já compilado; nenhum dado comercial é publicado.

**Espera de shaders:** `toolchain/shader_budget.py` substitui o timed wait de Winpthreads pelo temporizador monotônico de alta resolução já disponível na plataforma. No controle nativo, o código anterior leva cerca de 16 ms para uma espera limitada a 4 ms e falha no novo teste de latência. A correção fica perto de 4 ms. O orçamento continua compartilhado por quadro; compute, probes, iluminação e alvos desconhecidos preservam a espera completa. Não há remoção indiscriminada de draws nem mudança de ABI/guest.

**Sessão manual e tela dividida:** sessão privada de aproximadamente 13 minutos em GPDX Kingdom Way (CTGP53), Alpine Skyway (CTGP54) e Dry Dry Falls (CTGP45, dois jogadores), com RX 580 2048SP, tela cheia 1080p, SMAA e frame generation desligada. O usuário confirmou engasgos na primeira passagem, ausência deles ao revisitar os mesmos trechos e nenhum crash; o processo terminou com código 0. O log mostra pausas de até 2,43 s associadas a compilações completas. A reserva VMA no heap principal chegou a 1648 MiB e depois caiu para 1136 MiB; a alocação atingiu 852 MiB e terminou perto de 438 MiB. Isso não demonstra vazamento contínuo nem mede toda a VRAM do driver; o HUD em MB mostra memória do processo.

O diagnóstico optativo `MK8_TRACE_SHADER_TARGETS=1` identificou esperas de 60–311 ms na cena dividida: alvos de cor/profundidade 8:9, de 720×810 a 960×1080, não recebem a marca `scalable` reservada a 16:9. O orçamento agora reconhece esse par específico do MK8 4.0.1, com validação de dimensões, proporção arredondada, formatos, flags, amostras e backends. Alvos auxiliares, cubos, probes, combinações desconhecidas e compute continuam síncronos; não há mudança da resolução. Teste nativo executa a fila real e verifica tanto o retorno limitado quanto a espera completa para alvos excluídos. Três/quatro jogadores e outras proporções não foram qualificados por essa extensão.

Comparação automatizada em Dry Dry Falls, dois jogadores, 1080p/SMAA, 9000 quadros por execução, cache da aplicação inicialmente vazio nas duas: nos quadros 3004–8990, a média passou de **54,96 para 59,21 FPS**, o pior quadro de **518,81 para 60,54 ms** e os quadros acima de 50 ms de **35 para 2**. No trecho 6100–8990, com aceleração contínua, foram 54,29 → 59,93 FPS e 19 → 2 quadros acima de 50 ms. Capturas e seus três quadros vizinhos excluídos. As posições variam com a simulação e o cache do driver não foi isolado: não é garantia de 60 FPS em todas as pistas. Não houve falha de processo; capturas 5000/7000 confirmam pista, karts e iluminação visíveis. Pausas obrigatórias de preparação antes desse trecho persistem. Evidência privada: `race-grand-prix-vuxzye_7` (anterior) e `race-grand-prix-chrwe8_a` (corrigido). Uma tentativa independente de normalizar chaves de pipelines foi descartada por não mostrar ganho (59,74 contra 59,73 FPS em solo); não integra o runtime.

**Seleção local:** havia sucesso com apenas um jogador quando o jogo solicitava dois. O guest reabria ShowControllerSupport a cada poucos quadros, embora o renderer continuasse a 60 FPS. Agora retorna `ControllerSupportCanceled` e preserva a notificação de foco. Na reprodução real, uma solicitação insuficiente voltou à classe de motor, com uma única chamada ao applet. Dois jogadores com entradas automatizadas escolheram Luigi/Yoshi e avançaram para os karts, sem o ciclo. Para teclado P1 e um controle P2, usar a opção existente **Controles começam no jogador 2**; não foi alterada a preferência pessoal do usuário.

**Medições e limites:** Luigi Circuit manteve 60,00 FPS médios nos quadros 3600–5990 em ambos os runtimes. Esse trecho inclui permanência fora da pista, portanto não representa uma volta completa. Em Koopa Troopa Beach, quadros 2400–4490, incluindo carregamento: original 58,99 FPS/pico 361,73 ms; corrigido com cache de aplicação vazio 53,76 FPS/pico 2358,66 ms; repetição corrigida reaproveitando seu cache 59,40 FPS/pico 262,12 ms. O cache do driver não foi isolado e o cache de tradução é invalidado ao trocar o runtime: esses números não demonstram ganho geral de FPS. A repetição confirma o peso da primeira compilação, mas pausas obrigatórias persistem. Capturas próximas são excluídas pelo `scripts/frame-stats.py`; imagens das duas pistas e da seleção/karts foram inspecionadas. Evidências locais nos diretórios `race-time-trial-*`, receitas em `local/ctgp-perf-check`.

A sessão manual acima acrescentou várias pistas consecutivas, memória e encerramento normal. Ainda falta qualificar voltas completas com imagem, áudio, controle, velocidade do relógio e reinício/save, além dos demais crashes relatados. Sem crash reproduzido nesses ensaios, sem qualificação de multiplayer entre PCs. `gameplay_verified=false`. A geração de quadros 120 já existe, mantendo simulação a 60; FPS nativo acima de 60 exige investigação separada dos relógios e da lógica guest, não apenas retirar o limitador.

**Regressões:** nova rodada com 25 testes da área aprovados (applet, orçamento de shaders incluindo cena dividida e alvos excluídos, stalls/cache/lifetime, filas/tabelas de shaders, prefetch e pré-compilados). O controle negativo com a implementação anterior falhou como esperado: mediana 15,94 ms/p95 16,05 ms para 4 ms solicitados; corrigido mediana 4,23 ms/p95 4,68 ms. Na nova rodada, mediana 4,11 ms/p95 4,43 ms. O teste usa as funções reais de temporização Windows. Os harnesses de filas precisaram declarar a nova dependência da plataforma; seus dublês abortam se a temporização, fora do escopo desses casos, for chamada. A dependência Zstandard ausente no Python global foi resolvida usando o ambiente privado já instalado. Runtime de host compilado e ligado com 220 unidades; guest preservado.

**Setup para teste:** `MK8-online-0.2.0-setup.exe`, 59.518.464 bytes, SHA-256 `d67bae4173969a711f458f3d35835d8483411b2666df971012102cbfbbc47a77`. Launcher release recompilado e host embarcado com chave `b70c0d85c11163cde636056ae750c10d2e612d00c3d36bae7189c216a36d27c7`. Auditoria dos 966 arquivos aprovada: fontes atuais, manifestos/hashes conferidos, sem dados de jogo/chaves/saves/caminhos pessoais. Instalação, abertura e desinstalação isoladas aprovadas, mantendo os dados de teste e restaurando registro/atalhos da instalação pessoal. Sem mudança visual nesta rodada; os testes de UI completos do redesign permanecem os registrados abaixo. Reinstalar manualmente e atualizar a build do jogo para aplicar na instalação existente; versão continua `0.2.0`. Sem commit, tag ou publicação.

## CTGP Deluxe como pacote de pistas opcional (Fase A) — 15/11/2026

**O que é:** as 64 pistas do CTGP Deluxe 1.1.1 nas vagas de pista existentes do 4.0.1, sem código do mod (o plugin é ARM de 32 bits, para o 3.0.3). Opcional e reversível: o launcher importa, liga e desliga. Jogo base, DLC e saves não são alterados, e as quatro combinações funcionam (base; base + DLC; base + CTGP; base + DLC + CTGP).

**Partes:**
- `toolchain/ctgp_pack.py` / `import_ctgp.py` montam `<dados>/ctgp/pack`:
  - a partir da pasta extraída do ZIP oficial, com hardlinks no mesmo disco (4,6 s, sem cópia);
  - CTGP fica só na pasta de dados do jogador; o repositório guarda apenas números (CT → rótulo de nome, lidos estaticamente do plugin 1.1.1, `PLUGIN_111`) e nomes de arquivo.
- **Vagas:**
  - copas 1–12 do CTGP nas 12 copas do jogo base (48 pistas);
  - copas 13–16 nas 4 primeiras copas do Booster Course Pass (`Cnsw_11`–`28`), visíveis só com o DLC ativo, pois as pistas do BCP estão no RomFS base e o DLC só as libera.
- **O que vai em cada vaga:**
  - a pasta da pista (sem o banco de sons próprio do CTGP; fica o da vaga);
  - as músicas N/F e variantes (LAP2, REPLAY);
  - a imagem de seleção, os ícones de copa;
  - os nomes de copa/pista no `message.sarc` 4.0.1 de 15 idiomas, com tags MSBT preservadas e os prefixos de plataforma (Wii, GBA…) vazios;
  - as músicas de título/menu, os sons de menu e o Lakitu.
  - Os `common.sarc`/`menu.sarc` do CTGP derrubam o menu do 4.0.1 e nunca são usados.
- **Runtime:** `runtime/mk8/support/romfs_overlay.c` implementa o gancho fraco `game_romfs_overlay()` com `MK8_ROMFS_OVERLAY`. É uma segunda sobreposição depois de `RECOMP_MOD_DIR`, que segue para a cabeça Mii. Uma pasta inválida encerra o jogo em vez de abrir o jogo base calado.
- **Launcher:**
  - cartão **Configurações → CTGP Deluxe** com importar, liga/desliga, estado e log, em pt/en/es;
  - `crates/installer/src/ctgp.rs` verifica o pacote antes de cada abertura (tamanho de cada arquivo, nada a mais);
  - com o CTGP ligado o jogo usa `save-ctgp`, criado uma vez como cópia de `save`;
  - build sem `pack_supported` recusa o pacote ligado.
- **Steam:** a sala publica `mk8_ctgp` (identidade do pacote ou `0`) e quem entra precisa do mesmo estado (`check_pack`).

**Problema encontrado e corrigido no runtime:**
- **Sintoma:** VRAM a 7,3 GB e RAM do jogo a 7,8 GB no sobrevoo inicial do GP. Uma corrida terminou em `VK_ERROR_OUT_OF_DEVICE_MEMORY` (`race-grand-prix-oz51459d`).
- **Bisseção** (GP, primeira corrida, até o sobrevoo):
  - não é o Lakitu, a música nem um arquivo de modelo;
  - é a lista de objetos `course_muunt.byaml` de `CT_00`, e nela os 7 `FireworksFc` (o Stadium original tem 2);
  - sem os fogos o pico cai a 1.648 MB, igual ao jogo base.
- **Mecanismo:** os fogos pesam a GPU, a resolução dinâmica do jogo refaz os alvos a cada poucos quadros em tamanhos novos (1499x843, 1546x870, 720x405…), e o runtime criava uma imagem por tamanho. `texture_retire` só liberava alvos substituídos depois de 60 s sem uso: ~700 imagens/s acumulavam.
- **Correção** (`toolchain/texture_retire.py`): alvo substituído sai após `MK8_TARGET_GRACE_FRAMES` (30, meio segundo), com a varredura na mesma cadência. O conteúdo dele já não existe nem no console. Texturas com conteúdo continuam com os 60 s.

| GP, 1ª corrida (quadros 3600–14000) | FPS médio | p99 | pior quadro | VRAM reservada / usada (pico) |
|---|---|---|---|---|
| jogo base (`race-grand-prix-x2kyzd8r`) | 59,89 | 17,7 ms | 72 ms | 1.648 / 1.459 MB |
| CTGP antes (`-70aahhh4`) | 56,22 | 35,1 ms | 138 ms | 7.373 / 7.314 MB |
| CTGP, carência 2 s (`-7dpwm7t1`) | 58,24 | 21,1 ms | 64 ms | 5.616 / 2.107 MB |
| CTGP, carência 0,5 s (`-cgxrwi9u`) | 57,84 | 22,6 ms | 80 ms | 2.928 / 1.732 MB |

Nessa corrida 6.043 imagens (17 GB) foram criadas e descartadas: a rotatividade da resolução dinâmica continua, só não acumula. Reaproveitar imagens entre tamanhos seria a próxima melhoria.

**Grande Prêmio completo com o CTGP** (`race-grand-prix-tovnrm2s`, 64.000 quadros, 18 min, cache frio):
- as quatro pistas do CTGP no lugar da copa Cogumelo:
  - Omatsuri Circuit;
  - Vanilla Lake 1;
  - Broken Pier;
  - Mystic Tangle.
- 12 pilotos, CPUs no traçado, itens e minimapa próprios; saída 0, sem `FATAL`;
- FPS médio por corrida: 58,2 / 59,2 / 59,8 / 59,8; p99 20,7 / 19,8 / 17,6 / 17,6 ms;
- picos isolados de 230–600 ms nas trocas de pista: compilação de primeiro uso com cache frio, como no jogo base;
- VRAM no pico: 3.696 MB reservados, 2.361 MB usados.

**Jogo base com a mesma correção** (`race-grand-prix-bm9gt9k4`, 1ª corrida): 59,91 FPS e p99 17,6 ms, como antes. A VRAM reservada no pico caiu de 1.648 para 1.136 MB.

**Validação:**
- Rust: fmt, Clippy e testes, incluindo 3 do `ctgp.rs` e a regra Steam.
- Python: 6 em `test_ctgp_pack.py`, só com dados sintéticos — SARC/MSBT ida e volta, mapeamento das vagas, nomes, montagem/verificação/importação e teste nativo de `romfs_overlay.c`.
- `test_texture_retire` com os casos novos.
- Navegador: `test_launcher_ctgp` (estados, importar, liga/desliga, bloqueio com o jogo aberto, en/es, 390 px), DLC e idiomas: 10 testes.

**Ainda não testado:**
- as copas do CTGP nas vagas do BCP (falta DLC importado aqui);
- outras pistas além das 4 da primeira copa;
- multijogador com o pacote em duas máquinas;
- os fantasmas de staff do contra-relógio e o fundo da tela de prêmio, que continuam os da pista original;
- os 5 nomes que a leitura do plugin não resolveu (`CT_08`, `0A`, `0D`, `37`, `3B`), que aparecem como "CTGP NN".

`gameplay_verified=false`.

### DLC importado e Fase B — 15/11/2026

**Booster Course Pass importado:**
- origem: `Downloads/…[0100152000023001][v65536].nsp`, 121 KB, com o `prod.keys` do `config.json`, por `toolchain/import_dlc.py`;
- verificado e anexado ao candidato pela build `--runtime-only`.
- **Pacote na disposição base:** a primeira copa do DLC mostrou "Moo Moo Mountain" (`CT_30`), correu a 60 FPS e trouxe o Lakitu do CTGP (`race-time-trial-ujfapcmy`).
- **Tela de copas com DLC + CTGP:** "Boo Cup" no lugar da copa Cogumelo, com nomes e imagens das 4 pistas CTGP (`race-time-trial-f6_8i48_`).
- **Os ícones das copas nessa tela continuam os originais.** Na tela de seleção eles vêm de dentro do `menu.sarc` do 4.0.1; os arquivos soltos `UI/cmn/race/ym_CupIcon*` que o pacote troca são os da corrida.

**Segunda disposição: no lugar das copas do DLC** (`--layout dlc`, seletor no cartão do launcher):
- as 12 copas do Booster Course Pass recebem as copas 1–12 do CTGP;
- o jogo base fica 100% original, e com o DLC ativo há as 48 pistas originais e 48 do CTGP ao mesmo tempo;
- as copas 13–16 do CTGP ficam de fora nessa disposição; trocar a disposição reimporta em segundos (hardlinks).
- **Testado:**
  - página do jogo base: copa Cogumelo e pistas originais, e a corrida carregou `Gu_FirstCircuit` original (`race-time-trial-m8_mnqio`);
  - página do DLC (R): "Boo Cup" com as 4 pistas CTGP, e a corrida carregou `Cnsw_11` com os arquivos do CTGP (`race-time-trial-7b9v6o3a`).
- **Limite visual dessa disposição:** os nomes do CTGP herdam o rótulo de plataforma da vaga ("Tour", "3DS", "N64", "Wii"). Esses rótulos (1461–1468) são os mesmos das pistas originais do jogo base, que nessa disposição continuam valendo.

A ordem real das copas do DLC (imagem `DLCnn` ↔ pasta `Cnsw_xy`) não segue o número da pasta (Rock Cup = `Cnsw_31`, `33`, `34`, `62`). Ela vem da tabela do próprio jogo, repetida pelo plugin, e foi conferida com os nomes `117xx` do 4.0.1 (11717 London Loop … 11720 Maple Treeway). A disposição base, que só usa as 4 primeiras copas do DLC, não muda: lá a ordem coincide.

**Fase B, parte sem código — concluída:**
- **Ícones das copas na tela de seleção:**
  - **Onde estão:** no 4.0.1 são texturas `ym_CupIcon<Nome>^h` de 200×200 em RGB565 tiled. Ficam num BNTX dentro de `menu.sarc` → `mn_L_CupSlctBtn_00.szs` (Yaz0, SARC de arquivos só com hash).
  - **Conversão:** o pacote decodifica os ícones coloridos do CTGP (`ym_CupIcon*_130x130^h`, 210×210; 15 em BC3 e o Blooper em BC7), reduz por média de área e grava sobre os ícones das vagas numa cópia do `menu.sarc` 4.0.1. O resto do arquivo não muda e o Yaz0 é gravado sem compressão (válido).
  - **Decodificador BC7:** modos 1 e 3–7; os modos de 3 subconjuntos (0 e 2) não são usados pelos ícones e são recusados. Um ícone ilegível mantém o original e a importação avisa.
  - `*_Nml^l` são normal maps, não os ícones.
  - **Na tela:** copas do jogo base com os 12 ícones do CTGP e as 4 primeiras do DLC com Life Mushroom, Ice Flower, Prankster Comet e Coin (`race-time-trial-x0ys7od8`).
- **Terceira disposição `dlc-late`:** copas 5–16 do CTGP nas 12 copas do DLC. Com `dlc` e `dlc-late`, as 64 pistas do CTGP ficam acessíveis ao lado das originais.
- **Testes:** 10 em `test_ctgp_pack`:
  - ícone convertido conferido texel a texel;
  - blocos BC3 e BC7 (modos 6 e 1, recusa do modo 0);
  - disposição `dlc-late`;
  - SARC de arquivos sem nome e Yaz0 de ida e volta.

**Fase B, parte com código — não iniciada, por decisão de escopo:** copas além de 24, botão aleatório e menus próprios do CTGP. A estrutura de gancho entra junto com o primeiro limite real alterado, no padrão já usado (`yaz0_native.py`: patch da unidade gerada validado por hash), e não como infraestrutura sem uso.

**Fase B, passo 1 — rastreamento com o jogo rodando (branch `ctgp-phase-b`, 16/11/2026, somente leitura):**
- **Ferramentas:**
  - `scripts/fnprof-diff.py` compara dois perfis `LARECOMP_FNPROF` e aponta a unidade gerada de cada função;
  - `MK8_TRACE_ENTRY=<endereço>[:x<reg>:<bytes>]` (`runtime/mk8/support/entry_trace.c`, ligado em `fnprof_hit` por `toolchain/entry_trace.py`) registra x0–x3, o chamador e bytes apontados por um registrador na entrada de funções escolhidas. Não muda registradores, memória nem fluxo; sem a variável o gancho fica desligado. Teste nativo: `tests/test_entry_trace.py`.
- **Perfis da tela de copas** (jogo base + DLC, sem CTGP, quadros 1760–1880): parado 2.805 funções; movendo o cursor por 6 copas 3.233 (428 novas); trocando de página (R).
  - 15 funções rodam exatamente 24 vezes (4 pistas × 6 movimentos). Entre elas `f_700043c2e8` (`main_089.c`), que recebe em x1 o registro da pista e usa o campo `+8` mais 100 como mensagem (rótulos 14xx → 15xx).
- **Registro de copa observado** (`MK8_TRACE_ENTRY=700043c2e8:x1:64`): por copa, 4 registros de 16 bytes `{ID da pista u32, -1, rótulo do nome u32, 0}`, com as copas a 0x80 bytes umas das outras num objeto da heap.
  - Cogumelo = IDs 27, 28, 19, 17 (rótulos 1401–1404); Flor = 16, 18, 20, 21; Estrela = 26, 29, 25, 24.
  - Os IDs internos das pistas não seguem a ordem das copas.
- **Construtor:** `f_70003f96b0` (`main_081.c`) é a única função com os 96 rótulos de pista.
  - Grava as copas como `objeto + copa × 0x80`, com índice limitado a 25 (`< 0x19`) e contagem em `+0x1430`.
  - Grava também um mapa pista → (copa, posição) de 8 bytes por ID, limitado a 123 (`< 0x7b`).
- **Tamanho do trabalho para copas extras (contagem no código gerado):**
  - o acesso ao vetor de copas com o limite de 25 aparece em 131 pontos de 10 funções;
  - o limite de 123 IDs de pista aparece em 129 pontos de 17 funções (entre elas `f_700050ccc0`, a dos ícones);
  - ainda faltam o caminho ID → pasta (`f_700089ed04`, por objetos virtuais) e os saves.
  - 16 copas do CTGP exigiriam 40 copas (o objeto tem lugar para 25) e IDs de pista ≥ 123: o objeto teria de ser realocado ou ampliado e todos esses pontos corrigidos.
- **Próximo passo (2):** localizar a alocação do objeto de copas (tamanho fixo), o mapa ID → pasta e os vetores do save indexados por ID de pista ou copa. Só depois decidir entre ampliar o objeto existente ou criar um segundo conjunto de copas só para o CTGP, com recordes num arquivo próprio.

**Fase B, passo 2 — IDs de pista (16/11/2026, somente leitura):**
- **A lista de pistas é um enum do sead:** uma string de 124 nomes separados por vírgula em `main+0xed765d`: `Invalid, Gu_Menu, Test, Reserved01 … Reserved14, Gu_MarioCircuit … Cnsw_68`.
  - O ID da pista é a posição menos 1. Confere com o rastreamento: Gu_MarioCircuit = 16, Gu_FirstCircuit = 27, Gu_WaterPark = 28.
  - O último ID é Cnsw_68 = 122, daí o limite de 123 (`0x7b`).
  - O nome da pasta é o próprio nome no enum (`Course/%s/%s`).
  - `f_700085bcd8` (`main_181.c`) e `f_7000a5f6d4` (`main_228.c`) usam essa string.
- **IDs livres:** a Nintendo deixou 14 reservados (`Reserved01`–`Reserved14`, IDs 2–15) e `Test` (ID 1). Uma pista com esses IDs seria lida de `Course/Reserved01/…`, pasta que a sobreposição pode criar.
- **Formato exato do objeto de copas** (construtor `f_70003f96b0`, 1.700 linhas, um único `return`):
  - copa = 0x80 bytes em `objeto + índice × 0x80`, com até 8 registros de 16 bytes `{ID u32, -1, rótulo u32, flag u8}` (vagas sem uso valem -1);
  - mapa reverso em `objeto + 0xC80`: 123 × `{copa u32, posição u32}`;
  - contagem em `+0x1430`: zerada e incrementada 24 vezes (12 copas base + 12 do DLC), e fica em 24. A 25ª entrada (índice 24 = a contagem) é a copa de batalha, com as 8 arenas até `Bu_DekaLine` (ID 70), escrita sem incrementar;
  - segundo mapa em `objeto + 0x1058` (123 × 8 bytes): o mapa reverso das arenas. O construtor do objeto (`f_70003f952c`) inicia os dois mapas com -1;
  - nenhuma das funções que leem copas lê a contagem: elas usam posições fixas.
- **Não há vaga livre:** as 25 entradas estão ocupadas e terminam exatamente em `+0xC80`, onde começa o mapa reverso. Uma 25ª copa de corrida, mesmo como prova de conceito, exige realocar o vetor de copas para uma área maior e corrigir todos os acessos:
  - o limite de 25 aparece em 163 pontos de 20 funções: 107 escritas do próprio construtor e 56 leituras em 19 funções (contagem completa da etapa 1 abaixo);
  - a base do mapa reverso (`+0xC80`) e a contagem (`+0x1430`);
  - a tela de copas (terceira página);
  - os IDs reservados 2–15 **não** servem para pistas novas (ver "IDs reservados" abaixo).
- **Etapa 1 feita (branch `ctgp-recomp`): copas numa área com lugar para 41.**
  - `toolchain/cup_relocation.py` altera a cópia de build de 11 unidades geradas, cada uma conferida por SHA-256. `main_082.c` e `main_115.c` são aceitas como ficam depois dos ganchos do diálogo Mii e da votação LAN (`toolchain/experimental.py`), que continuam aplicados.
  - O construtor fica igual e, no seu único `return`, entrega o objeto a `mk8_cups_built` (`runtime/mk8/support/cups.c`), que copia as 25 entradas para a área nova; as 16 entradas a mais começam vazias (registros -1).
  - As leituras passam a aceitar até 41 (`0x29`) e calculam a entrada por `mk8_cup_entry`: a área nova para o objeto do construtor, a conta original (com limite 25) para qualquer outro.
  - Cada limite é seguido pelo registrador do índice até a conta `base + (índice << 7)`: rótulos são ignorados, `goto` dentro da função é seguido e chamadas só são aceitas com o índice em registrador preservado (`x19`–`x28`). São 58 limites e 56 contas em 19 funções (dois limites de `f_700048e190` chegam à mesma conta); cada função é conferida por esses dois números e um limite que não chega à conta recusa a build.
  - A primeira versão (commit `65d0bc4`) só pegava limites com a conta logo em seguida: 42 contas em 9 funções. As outras 14 (por exemplo `f_70004a3940`, que copia o registro escolhido para a seleção) continuavam lendo o objeto original; uma copa acrescentada seria mostrada na tela e ignorada ao escolher a pista.
  - O mapa reverso e a contagem continuam no objeto original. `MK8_CUPS_RELOCATE=0` desliga tudo.
  - Testes: `tests/test_cup_relocation.py` (5: alteração sintética, incluindo rótulos, `goto` e chamadas; as 11 unidades verificadas como a build as recebe; recusa de contagem diferente; harness nativo da cópia/entradas vazias/desligamento).
  - No jogo (15/11/2026, com DLC): contra o relógio com a mudança ligada e desligada mostra a mesma tela de copas; o rastreador do painel de pistas (`MK8_TRACE_ENTRY=700043c2e8:x1:64`) leu os 24 registros da área nova com a mudança ligada e os 24 do objeto original com ela desligada. Grand Prix completo a 60 FPS, sem erros no log. Repetido com as 56 contas: mesma tela, contra o relógio a 60 FPS, Grand Prix até a volta 3/3 a 59–60 FPS, sem exceções.
  - Ainda não mostra copa nova: é só a base.
- **IDs reservados não servem para pistas novas** (experimento de 15/11/2026, só local):
  - O jogo converte o ID numa posição das tabelas por pista (imagem, música, recordes, fantasmas…): `ID − 16` para `ID < 75` e `ID − 27` acima. Para `Reserved01` (ID 2) a posição é -14.
  - Experimento: uma 26ª copa com os IDs 2–5 e pastas `Course/Reserved01–04` (cópias de uma pista do jogo, com `.barslist` reescrito), mostrada no lugar da Mushroom Cup. Com as 42 contas, a tela mostrou os nomes escolhidos e as imagens das pistas DLC01–04, e a corrida carregou a pista original. Com as 56, o jogo parou na tela de copas lendo `0x18` (`f_70004a5c48`, chamada por `f_70004a3940`), com `x9 = -14`.
  - Usá-los exigiria mudar essa conversão nos 129 pontos limitados a 123 e ampliar todas as tabelas por pista.
  - Também ficou registrado: a imagem do menu é `UI/cmn/menu/ym_CoursePict_<sufixo>^u.bntx`, com uma lista fixa de sufixos (48 pistas base, 8 arenas, DLC01–48, Random); o fundo do troféu é `UI/cmn/ending/ym_AwardBG_<nome>_00^o.bntx`; a música vem de nomes `pBGM_…` no binário, escolhidos por ID.
- **Caminho escolhido (15/11/2026): copas CTGP reusam os IDs das pistas originais e desviam os arquivos.**
  - O índice da RomFS é montado uma vez no início (`runtime/services/fs.c`, `upstream`); não há gancho por abertura de arquivo. Então o desvio é feito no jogo, trocando o **nome** da pasta.
  - `f_700089ec04` (`Course/%s/%s`) e `f_700089ed04` (`Course/%s`), em `main_186.c`, recebem o objeto de configuração da corrida: ID da pista em `+0x1a0`, e o nome vem de `f_700001b4ac(ID + 1)` (o enum). Para o ID 1 (`Test`) o jogo usa um nome próprio guardado em `+0x1a4`.
  - Rastreio (15/11/2026, `MK8_TRACE_ENTRY=700089ec04:x2+180:64`): `+0x1a0` = `0x1b` saindo da Mushroom Cup e `0x10` saindo da Flower Cup; nada perto indica a copa. A copa escolhida será anotada pelo runtime nos leitores que copiam o registro escolhido para a seleção (`+0x2084` copa, `+0x2088` pista: `f_70004980a0`, `f_7000498e90`, `f_70004a3940`).
  - Plano: (1) esses leitores avisam a copa escolhida; (2) depois de escolher o nome, os dois montadores de caminho perguntam ao runtime, que devolve `CTGPnn` quando a copa é acrescentada e a pista é dela; (3) a importação monta `Course/CTGPnn` com os arquivos da pista CT (`Course_CTGPnn.bars`/`.barslist` renomeados, formato já conferido byte a byte); (4) depois, nomes (rótulos novos), imagem do painel e música.
  - Limites conhecidos: recordes e fantasmas de uma pista CT ficam junto com os da pista original cujo ID ela usa (no save separado do CTGP); uma corrida aleatória logo depois de uma copa CTGP precisa zerar a anotação.
  - O rastreador aceita deslocamento no registrador (`x2+180:64`), com teste.
- **Copa CTGP acrescentada funcionando (15/11/2026, branch `ctgp-recomp`, teste local):**
  - `MK8_CUPS_EXTRA=<ID>:<rótulo>:<pasta>,…` (4 por copa, `;` entre copas): só aceita IDs que já estão numa copa de corrida (as tabelas do jogo existem para eles); o mapa reverso e a contagem ficam como estão. Inválido: o jogo para com o motivo.
  - Os leitores que copiam a pista escolhida (`f_70004980a0`, `f_7000498e90`, `f_70004a3940`, para a seleção em `+0x2088`) e o do Grand Prix (`f_70004fb290`, que copia as 4 pistas da copa para a lista do GP) chamam `mk8_cup_select`, que anota a copa. Os dois montadores de caminho (`main_186.c`, conferida por SHA-256) pedem o nome a `mk8_course_folder`, que devolve a pasta da pista quando a copa anotada é acrescentada e a tem.
  - `MK8_CUPS_PREVIEW=<copa>` (diagnóstico) mostra a primeira copa acrescentada no lugar dessa.
  - Pastas: `Course/CTGPnn` = arquivos da pista original do ID emprestado com os da pista CT por cima (a pasta nova não tem o recurso de cair na original). O jogo lê o banco de sons com os dois nomes (`Course_CTGPnn.bars`/`.barslist` e `Course_<original>.bars`/`.barslist`), então os dois ficam na pasta.
  - Teste com as 4 primeiras pistas do pacote (IDs 27, 28, 19, 17 → `CTGP01–04`) no lugar da Mushroom Cup: contra o relógio carregou `Course/CTGP01` a 60 FPS; Grand Prix com `Course/CTGP01` e depois `Course/CTGP02` (corrida 2), 8 corredores, 57–60 FPS, sem exceções. As pistas originais continuam nas copas delas.
- **Terceira página na tela de copas (15/11/2026, branch `ctgp-recomp`):**
  - O jogo tem duas páginas fixas: `f_7000494b44` monta os 12 botões com as copas 0–11 e `f_7000495564` com as 12–23 (cada botão em `tela + 0x4c0 + i×8`, a copa dele em `+0x3d0`); a navegação (`f_70004966c8`, máquina de estados) alterna o byte de página `tela + 0x5a3` entre 0 e 1 com L/R (bits 11/12 da entrada) ou passando da borda.
  - Com copas acrescentadas, o runtime guarda a página mostrada (base, DLC e uma por 12 copas acrescentadas): `mk8_cup_page_turn` anota o sentido logo depois de cada troca do byte, e as duas montagens pedem a copa de cada botão a `mk8_cup_page_id`. O byte do jogo continua alternando 0/1; só a lista de copas muda. Ao abrir a tela, a página é a da copa escolhida.
  - A checagem de DLC por copa (`f_7000863428`, `main_182.c`), que a consulta de estado (`f_7000494e44`) faz para as copas a partir da 13ª, responde pelo runtime para as acrescentadas: 0 (sem restrição, como uma copa DLC comprada) com pistas, 1 vazia. Rastreio: com 3 a copa aparecia com `???` e não podia ser escolhida.
  - `f_70004a3940` escolhe a pista pelo ID e acha a copa no mapa reverso (sempre uma copa do jogo): passou a chamar `mk8_cup_by_course`, que mantém a copa acrescentada quando as duas têm uma pista em comum (antes ela trocava a copa para 0 logo depois da escolha e a corrida carregava a pista original).
  - No jogo, sem modo de diagnóstico: R, R vai de base para DLC e para a página CTGP; L a partir da base vai direto para ela; escolher a copa e correr carregou `Course/CTGP01` a 60 FPS. Sem copas acrescentadas a tela fica igual.
  - Cada troca de página tem uma parada de ~380 ms (49 FPS no intervalo de 2 s) também sem copas acrescentadas (mesma entrada, 15/11/2026): já existe no jogo, não vem desta mudança.
  - Falta nesta tela: ícones das copas acrescentadas (a tabela de 24 ícones dá o da última, Spiny, para todas).
- **Importação "em copas novas" (16/11/2026, branch `ctgp-recomp`):**
  - `ctgp_pack` disposição `added` (`import_ctgp.py --layout added`, opção no launcher): cada pista CT `i` ganha `Course/CTGPnn` (arquivos da pista da vaga que a disposição `base` lhe dá, com os da CT por cima; o banco de sons da pista emprestada também como `Course_CTGPnn.bars`, e o `.barslist` dela renomeado — refeito igual ao do jogo nas 108 pistas), `CTGPnn_N/F.bfstm`, `ym_CoursePict_CTGPnn_00^u.bntx`, nomes em rótulos novos (`30000 + copa`, `31000 + i`, `31100 + i` na abertura) em todos os idiomas, ícones (`cup_select_add_icons`) e o `MK8_CUPS_EXTRA` no manifesto (`cups_extra`). Com hardlinks: 1.309 arquivos em segundos. Os IDs vêm do enum de pistas (`COURSE_IDS`); o runtime só aceita IDs de copas de corrida (a vaga de Animal Crossing é `Du_Animal_Spring`, ID 64, aceito).
  - Launcher: `cups_supported` no manifesto da build (só a build completa o marca; `--runtime-only` mantém o da biblioteca do jogo); `ctgp::launch_cups` dá ao jogo o `MK8_CUPS_EXTRA` do pacote `added` e recusa uma biblioteca sem suporte; `/api/ctgp/import` aceita `added`; textos em pt/en/es.
  - Área de copas: 49 lugares (25 do jogo e duas páginas de 12). Com 41, a quarta página apontava as 8 vagas vazias para copas inexistentes (o jogo cairia na Mushroom Cup); agora são copas vazias, travadas, com o ícone vazio.
  - Imagens: o gerenciador de texturas do menu (`f_7000405f74`) é criado com lugar para 150 (rastreio: contagem 150 de 150); as 105 imagens do jogo mais 64 não cabiam e as 16 últimas não entravam (o painel mantinha a anterior). Ganhou um lugar por pista acrescentada (`mk8_course_picture_places`, contado do `MK8_CUPS_EXTRA`, porque é criado antes das copas). Tentativas descartadas: o pool `UIHeap_CourseTex` (124) e o tamanho da sua heap não eram o limite; imagens reduzidas a RGB565 não resolviam e desbotavam (as originais são sRGB).
  - No jogo (pacote real, 16 copas): páginas 3 e 4 com ícones, nomes e imagens próprios; vaga vazia da página 4 não abre corrida; contra o relógio da copa 13 (`CTGP49`, ID 75 de DLC) com música própria a 60 FPS; Grand Prix da copa 1 (`CTGP01` → `CTGP02`) a 57–60 FPS; sem copas acrescentadas, contra o relógio e Grand Prix iguais ao jogo a 60 FPS.
- **Ícones das copas acrescentadas (16/11/2026, branch `ctgp-recomp`):**
  - O ícone de cada botão é um quadro da animação `P_CupIcon_00` (padrão de textura `FLTP`, curva em degraus) de `mn_L_CupSlctBtn_00.szs`: o quadro = o número da copa; com 24 quadros, as copas a partir da 25ª ficavam no último (Spiny).
  - `ctgp_pack.bntx_add_textures` acrescenta texturas ao BNTX (cópias do `BRTI` de uma textura-modelo com nome e imagem novos) e refaz toda a disposição pelo `_RLT`: vetor de ponteiros, `_STR` com o `_DIC` (árvore Patricia, refeita igual à do jogo), blocos `BRTI`, dados `BRTD` alinhados e o `_RLT` novo. Sem texturas a acrescentar, o arquivo sai igual até o `_RLT` (que só muda a forma de listar os mesmos ponteiros).
  - `flan_add_pattern` acrescenta chaves ao `FLTP` (quadro 25 + k = ícone k) e os nomes que faltam à lista de texturas; sem chaves novas, o arquivo sai igual. `cup_select_add_icons` junta os dois: ícones CT (130×130, BC3/BC7 decodificados e reduzidos a RGB565 como na fase A) nas copas acrescentadas e o ícone vazio do jogo (`ym_CupIconBack^h`) nas vagas sem copa até a 16ª.
  - No jogo (teste local, ícone Boo do CTGP): a terceira página mostra o Boo na copa acrescentada e o ícone vazio nas outras 11; as páginas base e DLC continuam com os ícones do jogo (o Spiny na última copa DLC).
- **Imagens das pistas CT no painel (16/11/2026, branch `ctgp-recomp`):**
  - `f_7000418ed0(nomes, &id, carregar)` monta `UI/cmn/menu/ym_CoursePict_<sufixo>^u.bntx` (sufixo = `nomes + 0x80`, índice ID + 1): com 1 carrega a imagem, com 0 acha a já carregada. O menu carrega todas de uma vez (`f_7000418e3c`: IDs 16–63, 67–122 e -1). As telas passam uma cópia do ID na pilha.
  - O runtime acrescenta as imagens `<pasta>_00` que a sobreposição tem: o menu as carrega depois das dele, com IDs a partir de 123, e o nome sai de `mk8_course_picture`. O painel de copa (`f_700043c2e8`) anota na entrada o registro que mostra e, onde lê o ID (`+0x3cc`) para a imagem, recebe o da imagem acrescentada; a tela do contra o relógio (`f_7000446068`, `+0xb4`) recebe a da pista da copa escolhida. O nome interno da textura no BNTX não importa (o CTGP traz `ym_CoursePict_Gu_City_00^u` dentro dos seus).
  - No jogo (imagens `CT_00`–`CT_03` do CTGP como `CTGP01–04_00`): o menu carregou as 4; a terceira página e a tela do contra o relógio mostram as imagens CT; a página da Mushroom Cup continua com as do jogo.
- **Música das pistas CT (16/11/2026, branch `ctgp-recomp`):**
  - O jogo lê a RomFS como imagem (`IStorage`) e o driver de RomFS do próprio SDK resolve os caminhos; o sistema de som abre a música por `nn::fs::OpenFile` (`sdk+0x50080`, achado pelo nome exportado no NSO do SDK) com `content://Audio/Resource/Stream/pBGM_<pista>_N.bfstm` (e `_F` na última volta), conferido com o rastreador.
  - Um gancho na entrada de `OpenFile` (`sdk_008.c`, SHA-256) pede o caminho a `mk8_stream_path`: numa corrida de pista de copa acrescentada (a troca de pasta aconteceu), `pBGM_*_N|F.bfstm` vira `<pasta>_N|F.bfstm` quando esse arquivo existe em `Audio/Resource/Stream` da sobreposição; senão, a música da pista emprestada. O arquivo novo está no índice da RomFS desde o início e é lido com o tamanho dele.
  - No jogo (teste local, músicas CT do pacote da Fase A renomeadas): Grand Prix da terceira página leu `CTGP01_N.bfstm`, `CTGP01_F.bfstm` na última volta e `CTGP02_N.bfstm` na corrida 2, a 59–60 FPS; menu, abertura e chegada com as músicas do jogo. O som em si não foi ouvido (teste sem áudio).
  - Ícones: o ícone do botão é um quadro de uma animação de troca de textura (`f_700043bb68` chama `f_70008ad3c4` com o quadro = copa); com 24 quadros, as copas acrescentadas mostram o último (Spiny). Acrescentar ícones exige texturas novas no BNTX de `mn_L_CupSlctBtn_00.szs` e quadros novos na animação.
- **Nomes próprios (15/11/2026, branch `ctgp-recomp`):**
  - Rótulos novos, sem tocar nos do jogo: `ctgp_pack.msbt_add` acrescenta rótulos a um MSBT só com `LBL1`/`TXT2` (o `Common.msbt` de cada idioma), refazendo a tabela de 101 baldes pelo hash do MSBT (`h = h × 0x492 + caractere`); refeito sem acréscimos, o `Common.msbt` de USen, EUpt e JPja sai byte a byte igual. O jogo lê só `UI/USen/message.sarc` nesta configuração.
  - Nome da pista: o rótulo do registro (`n`) e, na abertura da corrida, `n + 100` com as marcas de controle do jogo. Nome da copa: `f_700041fd6c` lê uma tabela de 24 rótulos (`main+0xf26c44`) sem limite; o runtime responde pelas copas acrescentadas (`MK8_CUPS_EXTRA` aceita `<rótulo da copa>=` no começo de cada copa). `main_084.c` é aceita como fica depois do gancho Mii.
  - Telas que acham a pista pelo ID: 8 leitores usam o mapa reverso (`+0xC80/+0xC84`) para achar a copa e a posição de uma pista e mostrá-la (o nome na tela do contra o relógio, por exemplo). Com uma copa acrescentada escolhida, `mk8_cup_by_slot` lhes dá a copa do jogo com os registros da copa acrescentada no lugar das pistas emprestadas; a tela de copas continua lendo a copa do jogo como é. `f_70004a3940` recebe também o ID da pista (`x25`) e devolve o registro da copa acrescentada; com outra pista, a corrida volta a ser de copa do jogo.
  - No jogo (teste local com as 4 primeiras pistas do pacote): a terceira página mostra "Boo Cup" e "GPDX Omatsuri Circuit", "Vanilla Lake 1", "Broken Pier", "Mystic Tangle"; a tela do contra o relógio e a confirmação mostram "GPDX Omatsuri Circuit"; Grand Prix a partir da terceira página com `CTGP01` e `CTGP02` a 60 FPS. O texto da abertura da corrida (`n + 100`) não foi capturado nas imagens.
  - Corridas que não saem de copa (16/11/2026): no VS com pistas aleatórias o jogo não chama nenhum dos leitores de copa (rastreio) e a configuração da corrida não guarda o modo (só o ID em `+0x1a0`), então uma copa acrescentada escolhida antes continuava valendo. Regra nova: só corridas "armadas" usam as pastas — a escolha de uma copa acrescentada (`mk8_cup_select`) arma a corrida da pista escolhida e as repetições dela; o Grand Prix (`mk8_cup_select_gp`, `f_70004fb290`) arma as 4 em ordem; qualquer corrida de outra pista desarma (IDs abaixo de 16, o curso do menu, não contam). Limite: um VS aleatório logo depois, cuja primeira pista sorteada seja a mesma ID da última pista CTGP corrida, ainda usaria a pasta CTGP nessa corrida.
  - Online: o launcher não passa `MK8_CUPS_EXTRA` em sessões de rede (cada máquina decidiria sozinha; o jogo troca IDs de pista, que as copas acrescentadas emprestam). Online valem as copas e pistas do jogo, com os demais arquivos do pacote.
  - Teste nativo da regra (`armed`) e no jogo: contra o relógio da copa 13 (`CTGP49`) e Grand Prix da copa 1 (`CTGP01` → `CTGP02`) a 60 FPS; contra o relógio sem copas acrescentadas igual ao jogo. O Grand Prix sem copas acrescentadas não foi repetido nesta versão (parado por falta de memória do sistema); o VS aleatório depois de uma copa CTGP foi coberto só pelo teste nativo. Recordes e fantasmas das pistas CT ficam com os da pista emprestada (save separado do CTGP).
- **Consequência para um conjunto próprio do CTGP:**
  - cabem até 15 pistas novas sem ampliar o espaço de IDs, mas o vetor original de copas não tem vaga livre (25 lugares: 24 copas de corrida e a de batalha; a etapa 1 acima abre 16) e a tela de copas só tem duas páginas de 12;
  - as 64 pistas do CTGP como pistas novas exigiriam ampliar o enum e os 129 pontos limitados a 123, o vetor de copas (131 pontos) e a tela de copas (terceira página), e separar os recordes do save.

**Fase B (código) — mapa da engenharia reversa (16/11/2026), sem alteração no jogo:**
- **Não há tabela estática copa → pista:** nenhuma permutação de 0–95 (nem de 0–47) em u8/u16/u32 nos segmentos de dados do `main`. O mapeamento é montado em tempo de execução.
- **Caminho das pistas:** `Course/%s/%s` (`main+0xf0d209`) e `Course/%s` (`+0xf0d223`) são usados por `f_700089ed04` (`main_186.c`). Ela pega o objeto da corrida via `0x70012f9e98`, lê um índice com limite em `+0x58` (u16), lê um byte em `+0x6a` e chama um método virtual (`rt_dispatch`). O nome da pasta vem de um objeto, não de uma tabela.
- **Inicialização da UI de menus:** `f_700040c5f4` (`main_083.c`) cria os pools de recursos do menu (tamanhos 0x35, 0x2a, 0x17, 0x10…) e usa as strings `*_00` de imagens de pista.
- **Rótulo de plataforma:** 1461 (`0x5b5`) só aparece no código como aritmética de datas (dias em 4 anos, em `f_70005645f8`…); o rótulo vem de dados, ainda não localizados.
- **Próximo passo para copas extras:** rastrear dinamicamente, com o jogo rodando, os objetos de pista e copa nos dois pontos acima (`FN_ENTER` com filtro de endereço, sem mudar comportamento). Só então decidir onde aumentar os limites, com testes de save.

**Fase B (código) — o que a leitura do 4.0.1 mostrou:**
- **Tabela de copas:** `main+0x12840b8` é a tabela estática de 24 ponteiros para os ícones (Mushroom…Thunder, DLC02–05, Charger00–11), com os ponteiros em relocações `R_AARCH64_RELATIVE` e não no dado.
- **Limite fixo no código:** `f_700050ccc0` faz `min(copa, 0x17)` antes de ler essa tabela, ou seja, 24 copas fixas.
- **Nomes de pistas:** `Gu_FirstCircuit_00`… em `main+0xee7de9` são montados por código (ADRP/ADD), sem tabela de ponteiros.
- **O que acrescentar copas exige** (em vez de substituir vagas): ganchos em várias rotinas com limites fixos (24 copas, 96 pistas), nas tabelas de pista/copa, nos saves dimensionados para 96 pistas, nas páginas da tela de copas e no online. É engenharia reversa de semanas, com risco a saves.
- **Plano:** antes, um teste nativo da tabela de ganchos em `FN_ENTER`; depois, cada limite com teste próprio.
- **Ainda dependem desse trabalho:** botão aleatório, menus e copas extras do CTGP.

## CTGP Deluxe — investigação, sem implementação — 14/11/2026

**O que o projeto declara** (ctgpdx.com: download, FAQ e aviso): a versão 1.1.1 "only works on Mario Kart 8 Deluxe version 3.0.3", e o site não explica por quê. A instalação é um ZIP de 3,86 GB (4,52 GB extraído) colocado na raiz do SD de um Switch desbloqueado. O Online Play foi removido, e local/LAN continuam. Os termos dizem "fan creations intended for personal use only and are not for sale or distribution". O pacote não foi baixado: os termos proíbem redistribuição e a extração deixaria o C: abaixo da reserva de 4 GiB.

**O que esta recompilação aceita hoje:**
- **Arquivos:** `RECOMP_MOD_DIR` sobrepõe `romfs/` e dá saves próprios ao mod (`runtime/mods.c`). O próprio `mods.h` diz "no game code".
- **Código:** só `main`, `sdk` e `subsdk0` do perfil 4.0.1 são recompilados, com hashes fixos.
- **Ganchos:** `rt_dispatch` aceita substituições por endereço só em chamadas indiretas. As chamadas diretas entre funções recompiladas não passam por ele. Toda função guest começa com `FN_ENTER(endereço)`, hoje usado só pelo perfilador.

**Por que um mod de código não funciona como no console.** Mods de código do Switch (exlaunch em `exefs/subsdk9` + `main.npdm`, ou patches IPS) fazem duas coisas, e as duas quebram aqui:
- **Ganchos por endereço:** eles escrevem instruções de desvio no `.text` do `main` usando endereços fixos da versão que conhecem (daí a trava na 3.0.3).
- **Código recompilado:** numa recompilação estática o código já virou C. Escrever instruções no `.text` em tempo de execução não muda nada, em qualquer versão.

**Caminhos, do menor ao maior:**
1. **Só arquivos sobre o 4.0.1** (já possível com `RECOMP_MOD_DIR`): substituições de pistas, música e interface podem funcionar. Copas e pistas extras, menus e opções novas dependem do código e não apareceriam. Formatos que mudaram entre 3.0.3 e 4.0.1 podem quebrar.
2. **Portar o código do mod para o 4.0.1:**
   - recompilar o módulo do mod como mais uma unidade do pipeline;
   - capturar os ganchos que ele instala no boot (escritas no `.text` do `main`) e aplicá-los como desvio na entrada das funções, com um `FN_ENTER` que consulte uma tabela de ganchos (exige recompilar o jogo inteiro uma vez);
   - mapear cada endereço 3.0.3 → 4.0.1 por comparação binária dos dois `main`, o que exige o `main` 3.0.3 do próprio usuário.
   Ganchos no meio de funções precisariam de pontos inseridos na recompilação.
3. **Recompilar o 3.0.3 como segundo perfil:** dispensa o mapeamento de endereços, mas todas as adaptações guest com endereço fixo (Mii, LAN, setjmp, Yaz0 e outras) teriam de ser refeitas para o 3.0.3. As do host em geral sobrevivem. A qualificação também teria de ser refeita.

**Varredura do pacote extraído pelo usuário (15/11/2026, só leitura, fora do repositório em `Documents/CTGPDX`; nada foi executado nem copiado):**
- **Tamanho e título:** 1.120 arquivos, 4,52 GB, tudo em `atmosphere/contents/0100152000022000/` (MK8 Deluxe).
- **Código:** `exefs/subsdk1` (Skyline, 42.869 B, build id `782d51e7…`), `exefs/main.npdm` e o plugin `romfs/skyline/plugins/CTGPDX.nro` (548.864 B). Não há `exefs_patches`.
- **Arquitetura — o fato decisivo:** o `main.npdm` do mod declara processo **32 bits** (flags `0x4`, espaço de endereço de 32 bits). O `main.npdm` do 4.0.1 deste projeto declara **64 bits** (`0x7`). `subsdk1` e o plugin são **ARM de 32 bits**: entrada `b` ARM `0xEA00001E`, `.dynamic` e símbolos ELF32 e importações `A32HookFunction`, `A32InlineHook` e `__aeabi_*`. O MK8 3.0.3 que o mod atende é, portanto, um executável de 32 bits, e o 4.0.1 é AArch64. Isso explica a trava na 3.0.3: a passagem para 64 bits mudou todo o código de máquina.
- **O que o plugin faz:** não importa nenhum símbolo do jogo; instala ganchos por endereço no `main` de 32 bits. Pelas strings:
  - 64 pistas `CT_00`–`CT_3F`, com música e arquivos lidos de `content://Course/` e `content://Audio/Resource/Stream/`;
  - ícones de copa extras (`L_CupIcon_18`–`25`) e um botão aleatório (`Random_00`, `RandomBtnOnOff`);
  - troca de fundo do menu;
  - versão `CTGPDelux010101`.
- **Arquivos (romfs):**
  - **novos, sem efeito sem o plugin** (1.020 arquivos): 64 pistas novas em `Course/CT_xx` (816 arquivos, 3,4 GB), 128 músicas `pBGM_CT_xx`, 64 imagens `ym_CoursePict_CT_xx`. Nenhuma substitui pista original; o jogo só as carrega se o código registrar os nomes `CT_xx`.
  - **substituem arquivos originais** (99): as músicas `BGM_MENU_*` e `BGM_TITLE*`, `StaticSysMenu.bars`, `JugemObj.bfres`, `message.sarc` de 15 idiomas, `common.sarc`, `menu.sarc`, `race.sarc`, telas de título e de carregamento, e 80 ícones de copa `ym_CupIcon*`.

**Consequência para os três caminhos:**
1. **Só arquivos sobre o 4.0.1:** aplicaria apenas os 99 arquivos que substituem originais. Não aparece nenhuma pista nova. As SARCs de mensagens e menus vêm da 3.0.3 e podem não corresponder às do 4.0.1, com textos ou layouts errados ou crash. Serve só como teste de compatibilidade de formato, não como "CTGP jogável".
2. **Portar o código:** não há comparação binária possível entre um `main` de 32 bits e um de 64 bits. Seria reescrever a lógica do plugin (registro de 64 pistas, copas, menus, música) como ganchos próprios nas funções AArch64 do 4.0.1, com engenharia reversa do 4.0.1. É um projeto novo de mod, não uma conversão; os 1.020 arquivos de pista seriam reaproveitados se os formatos forem os mesmos.
3. **Perfil 3.0.3:** o recompilador (LASRecomp/SMM2Recomp) traduz só AArch64; não há suporte a A32/Thumb. Exigiria um front-end ARM de 32 bits inteiro, mais a refação de todas as adaptações guest. É o caminho mais caro.

Nenhum dos três dá o CTGP completo no 4.0.1 sem um projeto grande. O passo 4 do roteiro abaixo (caminho 1) só deve ser tentado como teste de formato, depois que o jogo for reimportado.

**Roteiro para testar depois (caminho 1, só arquivos; nenhum passo altera código):**
1. Baixar o ZIP pela página oficial, para uso pessoal. Nunca colocá-lo em `upstream`, testes, releases ou no setup.
2. Listar sem extrair e guardar a lista fora do repositório:
   `local/python/Scripts/python.exe -I -c "import zipfile,sys; z=zipfile.ZipFile(sys.argv[1]); [print(i.file_size, i.filename) for i in z.infolist()]" "<CTGP.zip>" > local/ctgp-lista.txt`
   Na lista, procurar o título (`atmosphere/contents/0100152000022000/`, MK8 Deluxe), a pasta `romfs/` e a parte de código (`exefs/subsdk*`, `main.npdm`, `exefs_patches/`). Isso decide entre os caminhos 1, 2 e 3.
3. Extrair só a pasta do título num diretório novo e vazio, em disco com espaço para os ~4,5 GB **além** da reserva de 4 GiB, por exemplo `<disco>/ctgp/0100152000022000/`. Não executar nada de dentro dela.
4. Rodar pelo roteiro de teste, que já força `LARECOMP_SAVE_DIR` para uma cópia isolada. Isso importa porque `RECOMP_MOD_DIR` sozinho redireciona os saves para a pasta do mod. Começar por menu e contra-relógio:
   `local/python/Scripts/python.exe scripts/test-race.py time-trial --last-frame 4800 --shots 3 --shot-step 1400 --timeout 300 --env RECOMP_MOD_DIR=<disco>/ctgp/0100152000022000 --env LARECOMP_LOG_FILES=1`
   O `RECOMP_MOD_DIR` deve apontar para a pasta que **contém** `romfs/`. O launcher recusa `RECOMP_MOD_DIR` quando um Mii do perfil está ativo (`mii_native.rs`), então nesse teste o perfil Mii fica desativado.
5. Registrar como evidência:
   - os arquivos lidos do mod (`LARECOMP_LOG_FILES`);
   - erros de formato e crashes;
   - imagens do menu, da seleção de copa e da corrida;
   - quais pistas e menus mudaram e quais continuaram originais (o esperado sem o código do mod).
   `gameplay_verified` continua falso.
6. Depois da varredura de 15/11, o caminho 2 é uma reimplementação do plugin em AArch64, e o caminho 3 exige um front-end A32 (veja acima). Qualquer um deles precisa de decisão do usuário antes de começar. O caminho 2 começa com um teste nativo da tabela de ganchos em `FN_ENTER` com funções sintéticas; só depois vem a recompilação do jogo inteiro.

**Caminho 1 testado — 15/11/2026.**

*Condições:* jogo reimportado do NSZ (`Importação 4.0.1 verificada`), build completa, PRs #18/#19 incluídas. Contra-relógio de 4.800 quadros com `LARECOMP_LOG_FILES=1`. As sobreposições parciais são hardlinks em `local/ctgp-overlay-*`; a pasta `Documents/CTGPDX` não foi alterada e o plugin `skyline/` nunca foi usado.

| Sessão | Sobreposição | Resultado |
|---|---|---|
| `race-time-trial-o33nrkca` | nenhuma (base) | 60 FPS até o fim |
| `race-time-trial-m5um97f1` | romfs completo do CTGP | **crash** aos 16 s ao entrar no menu: `c0000005` em `0x90`, `f_70008bab3c`, logo após ler `UI/cmn/menu.sarc` |
| `race-time-trial-n4fawqy7` | sem `UI/cmn/menu.sarc` | **crash** no mesmo ponto: `c0000005` em `0`, `f_70005908a8` (resta `common.sarc`) |
| `race-time-trial-ssw00gbi` | sem `UI/` | 60 FPS até o fim; músicas de título/menu, `StaticSysMenu`, Lakitu do CTGP carregados |
| `race-time-trial-lzz6p1u3` | sem `UI/`, só `message.sarc` | 60 FPS até o fim |
| `race-time-trial-79ux_uty` | `CT_00` no lugar de `Gu_FirstCircuit`: arquivos da pista, `MapObj`, música e imagem; banco de sons da pista original | **pista CTGP correu**: modelo, cenário, objetos, minimapa e música próprios; 60 FPS, máximo 18 ms, sem erro |

**Conclusões:**
- O romfs do CTGP **como está** não funciona no 4.0.1: as SARCs de interface `common.sarc` e `menu.sarc`, montadas para 3.0.3 e para o plugin, derrubam o menu.
- Os formatos de pista são os mesmos do 4.0.1: modelo `FRES 0.5.0.3`, KCL, AAMP, `VFXB`, BNTX e BYAML. A música `FSTM` v3 e o Lakitu `FRES 0.5.0.2` também carregaram.
- **Uma pista CTGP corre no 4.0.1 sem nenhum código**, ocupando a vaga de uma pista existente.
- `gameplay_verified=false`: o teste cobriu uma pista, uma volta parcial e só o contra-relógio.

**Caminho 2 — plano, a decidir com o usuário (nada foi implementado):**
- **Fase A — pistas em vagas, sem código.**
  - Uma ferramenta local (`toolchain/ctgp_slots.py`) monta uma sobreposição privada em `local/`, com hardlinks quando o disco permite, a partir da cópia do usuário. Ela nunca vai para repositório, release ou setup.
  - Mapeia `CT_xx` para vagas existentes: arquivos de `Course/<vaga>`, `pBGM_<vaga>_N/F`, `ym_CoursePict_<vaga>_00^u` e o nome da pista no `message.sarc` (MSBT dentro da SARC).
  - Bancos de som da pista: cada `Course_CT_xx.barslist` (ARSL) aponta para o banco de uma pista original (`CT_00` → `Gu_DossunIseki`). A primeira versão usa o banco da vaga.
  - Limite: 48 vagas originais, ou mais 48 do Booster Course Pass (`Cnsw_*`, mesma estrutura) com o DLC importado. As 64 pistas não cabem todas ao mesmo tempo; o usuário escolhe ou alterna conjuntos.
  - Launcher: opção "Pacote de pistas" com ativação, como o DLC, e `RECOMP_MOD_DIR` só no processo filho. Nas salas da Steam, exigir o mesmo pacote (hash), como a regra de DLC.
  - Testes: unidade da montagem com arquivos sintéticos, e GP completo com quatro pistas CTGP (imagem, áudio, voltas, reinício e save).
- **Fase B — comportamento do CTGP, com código.** Copas e pistas extras além das vagas, botão aleatório e menus do CTGP.
  - Engenharia reversa, no AArch64 do 4.0.1, da tabela de pistas e copas e das telas de seleção.
  - Ganchos próprios aplicados pelo pipeline: por unidade gerada, como `yaz0_native.py`, ou por uma tabela de ganchos em `FN_ENTER`, com validação de hash.
  - Layouts de menu refeitos sobre as SARCs do 4.0.1, porque as do CTGP derrubam o menu.
  - Cada gancho com teste nativo e prova em corrida.
- **Fase C — multijogador** com o pacote: validação em duas máquinas, como exige o projeto.
- **Limites legais:** o CTGP é de uso pessoal e não pode ser redistribuído. A ferramenta só lê a cópia do próprio usuário; nada do pacote entra em fontes, testes públicos ou releases. Créditos e termos ficam em `docs/THIRD_PARTY.md` quando houver código.

## PR #12 (DLC e Configurações) e PR #9 integradas — 13/11/2026

Merge de `pr-12` (PlugNChug: Booster Course Pass verificado, segunda variante verificada do NSP base, aba **Configurações** com 58 opções do F1, avisos fixos dispensáveis); a PR #9 (recompilação acessível após a build) vem incluída no primeiro commit dela. Os 17 blocos de conflito eram aditivos e foram resolvidos mantendo os dois lados: verificações Mii + raiz do DLC e `SDL_VULKAN_LIBRARY` + `MK8_DLC_ROOT` na abertura do jogo; estados Mii/salas + `dlc`/`dlc_import` no status; `steps(root)?` com `start_steps_guarded` genérico; a importação de DLC passa a bloquear **Jogar** dentro de `start_game`; traduções mescladas como JSON (116 chaves novas; mantido "Automatic"); seção Mii redesenhada da fix-chore + nova seção Configurações. O teste de nome de usuário da PR não foi trazido, porque o campo foi removido na fix-chore, onde o multiplayer usa o Mii.

**Conflito semântico corrigido:** `toolchain/dlc.py` e o hook MiiModel de `toolchain/host.py` adaptam o mesmo caminho de arquivo de sistema em `services/fs.c`. O hook Mii roda antes, e o DLC recusava a forma já adaptada (`test_mode_patches`/`test_host_layout` falhavam). Agora `dlc.py` aceita exatamente uma das duas formas conhecidas e, na adaptada, compõe DLC → `MK8_MII_RESOURCE_DIR` → `sysdata`, mantendo a recusa de truncamento. Novo `test_adaptation_composes_with_mii_resource_mount` usa os arquivos reais do upstream. O roteador simulado do teste de recompilação (#9) passou a servir `.cjs`/`.wasm` e a reescrever o import `three` como o servidor real.

Validação: formatação, Clippy do workspace com `-D warnings` e 65 testes Rust; Python: DLC (11), configurações, importação, pipeline, conversor MiiModel, adaptações experimentais, `test_mode_patches`, `test_host_layout` e `test_prebuilt_host`; navegador: e2e (21), idiomas (3), DLC no launcher (4), editor Mii e configurações. Runtime recompilado com `--runtime-only`. `local/race-time-trial-q45u1qzo`: saída 0, serviço `aoc:u` novo (`installed=0` nesta máquina sem DLC), montagem `system data 0100000000000802` pelos recursos Mii gerados, retratos na grade Mii e o Mii com rosto e capacete. DLC em multiplayer continua não qualificado: anfitrião e convidado com estados de DLC diferentes ainda não são bloqueados nem avisados.

## Importação NSP/NSZ — segunda variante verificada do jogo base

O erro “Conteúdo do MK8 base ou da atualização 4.0.1 ausente no pacote” foi reproduzido com um NSP cujo programa base é `6d1fd4733f0e29b754081d2bf0c56d702ad89a86ea30e67b69bb84a0a66c8b0d`. O importador aceitava apenas `e1ace5248218fa6393ec1637ce8c2c7943fb1d126c2dea93135d641cfd692183`. Os dois têm o mesmo tamanho, mas conteúdo binário diferente; renomear o arquivo não satisfaz a verificação de integridade.

A seleção agora aceita essas duas identidades explícitas do programa base. Mantém o SHA-256 completo de cada NCA reconstruído, os conteúdos fixados da atualização, a integridade do LibHac e os hashes exatos do ExeFS 4.0.1 AArch64. Bases desconhecidas ou pacotes com ambas as variantes são recusados. A reserva de disco considera uma base por importação, sem somar o espaço das duas alternativas.

Validação: 5 testes do importador, 5 de acesso a arquivos e 3 de armazenamento passaram. Fixtures autorais cobrem as duas identidades, NCA e NCZ, importação de contêineres PFS0, tamanho/hash divergentes, seleção ambígua e orçamento de disco. Nos arquivos privados, a nova variante foi importada com a atualização em 47,3 s; passaram a integridade do LibHac, os hashes do ExeFS e a versão NACP. Todos os 6.597 arquivos do RomFS (12.131.696.580 bytes) são idênticos à extração que já funcionava. A build completa usando a configuração NSP concluiu em 41,2 s com os caches existentes, e os hashes do candidato resultante foram conferidos. Essas durações não representam uma build sem cache. Configurações salvas, arquivos de usuário e a instalação original foram preservados; as saídas novas ficaram nos dados de desenvolvimento isolados. Não houve nova execução do jogo nem qualificação de gameplay; `gameplay_verified` permanece falso.

## DLC — importação e controle no launcher

Prontidão dos campos de DLC: as mesmas tiles da etapa 2 recebem contorno verde e confirmação quando o NSP/chaves são encontrados. A API de consulta é somente leitura e reutiliza a seleção de chaves do importador (campo explícito, configuração salva ou detecção automática). O cliente verifica novamente ao digitar, escolher arquivos e atualizar o estado, descartando respostas de caminhos antigos. A cor não substitui validação de conteúdo, hashes ou descriptografia. Testes autorais cobrem arquivos presentes/ausentes, seleção explícita/automática de chaves e a rejeição de uma resposta atrasada para um caminho anterior. Contornos e marcas foram conferidos em desktop e celular; launcher release recompilado.

Integração da interface: o script privado continuava abrindo `target/release/Launcher.exe`, mas a branch de DLC havia partido do master sem o commit de recompilação ainda separado. A branch agora incorpora o commit original `d09565e`, preservando o layout com **Recompilar jogo** e **Jogar agora** juntos abaixo do banner verde. Não houve alteração no script privado ou no diretório de dados.

Reinstalação explícita: o cartão de DLC instalado oferece **Reinstalar ou selecionar outro NSP**. A API encaminha a opção booleana até `--reinstall` no importador; esse caminho valida/extrai o pacote selecionado mesmo quando os arquivos atuais estão íntegros. A publicação preserva a instalação anterior em backup, sem mudar a preferência de ativação, configuração ou saves. Falhas de validação deixam a instalação atual e o candidato intactos. O perfil segue limitado ao mesmo Booster Course Pass verificado; isso não amplia versões ou títulos aceitos. Validação: 10 testes de importação/IPC de DLC, 43 testes Rust, Clippy e formatação aprovados; 24 testes de navegador passaram e 1 de relay foi pulado, incluindo recompilação visível e reinstalação de DLC instalado. A reinstalação do NSP privado pela API e pelo supervisor reais terminou com backup criado, candidato e configurações idênticos, preservando a preferência de DLC. Launcher release recompilado; runtime/guest não foram alterados.

O NSP adicional fornecido pelo usuário (121.056 bytes) foi inspecionado em uma pasta privada de desenvolvimento. O CNMT identifica `AddOnContent` com título `0100152000023001`, associado ao aplicativo `0100152000022000`, e seu registro de conteúdo corresponde ao tamanho e SHA-256 do NCA de dados. A descriptografia com as chaves do usuário e a extração pelo LibHac com `ErrorOnInvalid` passaram. O RomFS adicional contém somente `contents.dat` (4.096 bytes) e `version.txt` (5 bytes). O RomFS combinado da versão 4.0.1 tem 48 pastas de curso `Cnsw_*`; isso é compatível com os recursos das pistas já estarem na atualização, mas não comprova sua execução nesta build.

O bloqueio confirmado era `aoc:u`: contagem e listagem devolviam zero. `toolchain/import_dlc.py` agora importa somente esse pacote verificado para um candidato experimental 4.0.1 já preparado, com bloqueio de preparação, reserva de disco, rejeição de links e publicação após validar hashes dos NCAs, associação do CNMT ao jogo e os dois arquivos extraídos. O ticket e as chaves do usuário são usados em memória pelo LibHac; nenhuma chave é gravada no manifesto. Um manifesto binário versionado e três registros no candidato permitem conferir a instalação e seus hashes antes de jogar. Uma instalação incompleta ou divergente é recusada, sem substituição automática.

`runtime/mk8/services/dlc.c` implementa descoberta, preparação e evento do conteúdo instalado; `toolchain/dlc.py` adapta somente a cópia privada verificada de `aoc:u` e `OpenDataStorageByDataId`. Sem manifesto, a contagem permanece zero e a preparação/montagem do DLC falha. Com manifesto e arquivos íntegros, o índice 1 é listado e o armazenamento monta os dois arquivos reais. Não há variável de ambiente que simule a instalação. Na execução real, o MK8 usou os comandos 8, 3, 7 e 5, depois abriu o armazenamento do título `0100152000023001`. Referências de protocolo e acesso em `THIRD_PARTY.md`.

Validação local isolada: importação do NSP real concluída e runtime recompilado com `--runtime-only` (213 unidades, ligação e 13 dependências verificadas), preservando a biblioteca recompilada do jogo. Passaram 7 testes de DLC, 5 do importador base e 5 de serviços/runtime. Os testes nativos executam o serviço com arquivos autorais: ausência, índice instalado, limites de entrada e saída, evento, título incorreto e arquivos/manifestos alterados. A importação cobre publicação, reutilização, falha do extrator, NCA alterado, caminho fora da pasta selecionada e preservação da configuração/candidato quando falha.

O jogo exibiu a Golden Dash Cup e iniciou Paris Promenade. Uma corrida Grand Prix de três voltas nessa pista terminou na tela de resultados (1º lugar), com saída normal após 16.500 quadros, em 284,2 s de sessão. As capturas registraram largada, corrida e resultados; a direção assistida e entradas programadas foram usadas. O save copiado foi atualizado após a chegada e carregado em uma nova execução, que voltou à seleção das pistas adicionais sem erro. Sem DLC, a mesma sequência de seleção permaneceu no menu da copa e o serviço registrou zero conteúdos instalados. Esses testes usaram saves copiados e pastas de sessão privadas; a instalação original e os saves pessoais não foram usados como destino.

O controle sem DLC também iniciou uma corrida base no Mario Kart Stadium, com captura aos 3.400 quadros e saída normal em 66,0 s. Isso verifica a entrada na pista base, não uma corrida base completa nesta rodada.

O usuário confirmou manualmente o funcionamento do protótipo. A interface agora oferece o cartão opcional **Conteúdo adicional**, após as três etapas de instalação: seleção de NSP/chaves, importação supervisionada com estado/log e reparo, em português e inglês. O controle **Ativar Booster Course Pass** fica na aba **Configurações**. O importador reaproveita a infraestrutura existente de processos e bloqueios; operações concorrentes, inclusive preparação direta pela CLI, recusam alterações. Durante o jogo, os controles ficam desabilitados e a API também rejeita a operação.

Os arquivos verificados ficam em `dlc/` na pasta de dados, independentes da identidade da build. A preferência fica em `dlc.json` e é lida ao iniciar o jogo; desativar não remove os arquivos nem modifica saves. O launcher fornece ao runtime a pasta verificada ou uma opção explícita de desativação, que também impede descoberta, preparação e montagem. O pipeline preserva o DLC em builds novas e migra a cópia antiga após conferir seus arquivos, sem excluir a origem. Um reparo só publica arquivos novos após validá-los, preservando o destino anterior em `dlc-backup-*`. Erros de acesso não são tratados como corrupção a contornar.

O candidato registra `dlc_supported`; a ausência desse campo em manifestos antigos equivale a falso. Essas builds continuam disponíveis para o jogo base, mas o cartão pede **Atualizar a build** antes de importar/alternar DLC, com um botão de atualização acessível na etapa 3. Não basta exibir uma preferência de ativação se o executável ainda não implementa o serviço.

Validação da interface: testes escritos primeiro reproduziram a ausência de persistência, bloqueio do runtime e controles; depois passaram 10 testes de DLC, 9 do pipeline, 5 de importação base e 5 de serviços/runtime. Os testes autorais também cobrem reparo com backup, preservação após falha, migração ao mudar a pasta de build e preferência desativada. Passaram 41 testes Rust do workspace, formatação e Clippy sem avisos. No navegador passaram 19 testes (16 gerais, com 1 pulado por falta de relay configurado, mais 2 de idiomas e 2 de DLC), incluindo importação, erros, alternância, tradução, atualização de runtime antigo e layout móvel sem rolagem horizontal. Launcher release e runtime de 213 unidades foram compilados, mantendo a biblioteca do jogo.

Duas execuções pela interface/API reais, com saves copiados, chegaram às capturas aos 2.000 quadros e saíram com código zero. Desativado: `aoc:u` retornou zero e a seleção mostrou o aviso de compra do DLC. Ativado após reiniciar o launcher: a preferência desativada foi recuperada, o controle pôde ser ligado e Paris Promenade ficou selecionável; houve preparação e montagem reais do conteúdo. Tentativas de alternar durante as sessões foram recusadas. Os hashes dos arquivos de usuário originais de desenvolvimento permaneceram idênticos. A importação idempotente do NSP real pela API/supervisor concluiu, com candidato e configurações idênticos. Uma tentativa anterior perdeu a captura por erros de swapchain Vulkan (`VK_ERROR_OUT_OF_DATE_KHR`); o processo privado foi encerrado, sem contar essa tentativa como aprovação ou alterar código gráfico.

Limites: não há alternância durante uma sessão do jogo, atualização/remoção automática, suporte genérico a outros NSPs/NSZs ou qualificação das 48 pistas. Áudio, controle físico, velocidade do relógio e multiplayer com DLC não foram qualificados nesta rodada; o indicador de 60 FPS nas capturas não substitui essas medições. Defeitos visuais preexistentes continuam visíveis. `gameplay_verified` permanece falso. As mudanças de DLC ficam registradas na branch `explore/dlc-support` para revisão; não houve PR ou release. Instruções em `README.pt-BR.md`.


No runtime Windows local da 0.7.1, selecionar **Online Play** com o CTGP Deluxe montado mostra um aviso para desativar o pacote e voltar a jogar online. O ensaio do MK8 4.0.1 chegou ao Online Play com a mesma biblioteca guest, com e sem CTGP. O aviso offline original apareceu com o CTGP desativado.

## Cores das copas e músicas das pistas na 0.7.1

O BNTX de seleção de copas do 4.0.1 guarda o canal vermelho de RGB565 nos bits 0–4. O conversor CTGP segue essa ordem ao gerar ícones para copas substituídas ou acrescentadas.

A importação do CTGP mantém os metadados dos eventos no banco de músicas do 4.0.1 e desativa a referência opcional de pré-carregamento dos streams substituídos. As copas acrescentadas compartilham os IDs das pistas originais, então nesse layout os dois tipos de pista leem desde o início dos arquivos correspondentes. As outras entradas do banco são preservadas. Pacotes existentes podem ser importados novamente. [Formato de recursos BARS](https://nintendo-formats.com/libs/aal/bars.html)

No contra o relógio de Omatsuri Circuit no Windows, o áudio do processo no ensaio de controle correspondeu à música de Mario Kart Stadium por cerca de 1,5 segundo. Com a importação corrigida, o áudio correspondeu à música de Omatsuri desde o início, tanto em copas substituídas quanto acrescentadas. Todos os ensaios usaram o mesmo host e dados privados 4.0.1. O menu de copas mostrou os ícones com as cores esperadas.

Cinco pistas reutilizam nomes localizados do `Common.msbt` do jogo base, entre elas Mario Circuit. O importador preserva os rótulos de console do jogo base e grava o campo de plataforma de cada pista CTGP em um pequeno arquivo versionado na sobreposição. O runtime só o aplica às copas importadas. Na Copa do Pinguim no Windows, o menu mostrou Mario Circuit com o rótulo 3DS e Frappe Snowland com N64. O contra o relógio carregou Mario Circuit do CTGP. Foram conferidos os 64 nomes em cada um dos 15 idiomas do pacote importado. [Créditos das pistas do CTGP Deluxe](https://www.ctgpdx.com/credits)

## Áudio de DS Rainbow Road e GBA Lakeside Park

A revisão 3 aproveitava os bancos de som junto com os IDs das pistas-base. Assim, DS Rainbow Road carregava o banco de Waluigi Pinball e Lakeside Park carregava o de Moo Moo Meadows. A revisão 4 gera listas com o banco da pista CTGP, quando disponível, e o `Course.bars` compartilhado. Gera as listas com o nome novo e com o da pista-base porque o jogo solicita os dois. Nos layouts de substituição, um banco vazio atende à solicitação direta do banco da pista-base quando a pista CTGP não traz um banco próprio.

Nas copas acrescentadas, DS Rainbow Road usa o evento de seis canais de 3DS Rainbow Road, de acordo com o `Course_Cnsw_38.barslist` que o CTGP fornece para essa pista. Na versão 4.0.1, Waluigi Pinball e Wario Stadium compartilham o stream de quatro canais. Reduzir o stream para quatro canais não restaurou a reprodução contínua nessa vaga. O evento compatível preservou os streams normais e de última volta na contagem de canais e na taxa originais.

Capturas no Contra o Relógio do MK8 4.0.1 no Windows compararam o áudio reproduzido com o stream do CTGP. DS Rainbow Road correspondeu nos primeiros dez segundos após a correção. Lakeside Park correspondeu antes e depois. Ambas carregaram somente o banco compartilhado de pista na revisão 4. O impulso normal do kart tem o mesmo início do efeito personalizado de Pinball. Só esse trecho não permite distinguir os dois.

Em Corrida VS de 100cc no Windows, o ensaio verificou separadamente as duas apresentações das pistas e o início das corridas. O jogo carregou a música comum da apresentação e não abriu os bancos de Pinball ou de Moo Moo Meadows. O áudio da corrida correspondeu às músicas personalizadas. O ensaio não cobriu a última volta nem todas as pistas do CTGP.

### Pistas que reaproveitam músicas de Mario Kart 8 Deluxe

O pacote CTGP 1.1.1 verificado inclui 57 pares de streams para a corrida e para a última volta. As outras sete pistas usam músicas de Mario Kart 8 Deluxe. Na revisão 4, sem redirecionamento para essas pistas, o evento herdado tocava a música da vaga emprestada. A revisão 5 usa o stream selecionado de Mario Kart 8 Deluxe na RomFS preparada para cada arquivo ausente. O redirecionamento existente mantém os IDs das pistas, e o importador retira o pré-carregamento do evento emprestado para tocar o stream correto desde o início. Arquivos fornecidos pelo CTGP têm prioridade. [Créditos das pistas do CTGP Deluxe](https://www.ctgpdx.com/credits)

| Pista do CTGP | Música selecionada |
| --- | --- |
| GBA Broken Pier | GBA Boo Lake |
| SNES Mario Circuit 2 | SNES Mario Circuit 3 |
| 3DS Mario Circuit | 3DS Toad Circuit |
| GCN Mario Circuit | GCN Yoshi Circuit |
| RMX Rainbow Road 1 | SNES Rainbow Road |
| SNES Donut Plains 2 | SNES Donut Plains 3 |
| GBA Luigi Circuit | GBA Mario Circuit |

As gravações do Contra o Relógio no Windows corresponderam às músicas selecionadas no início das sete corridas. No controle da revisão 4, Broken Pier tocou a música de Sweet Sweet Canyon. Na revisão 5, a Sweet Sweet Canyon original continuou tocando sua própria música com o CTGP ativo. A sobreposição verificada mantém os IDs das pistas e contém os 128 arquivos de áudio esperados. Os arquivos da última volta foram comparados às fontes pelo hash.
