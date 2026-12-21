# Pipeline de Reels Sylv (autônomo)
> Contexto completo e regras atuais: ver pipeline/CONTEXTO_BORGES.md (ler primeiro).

Setup em sessão nova:
  mkdir -p /home/claude/sa /mnt/user-data/uploads
  cp pipeline/{fs_lib,fs,r2,fl2,flbase,sfx2}.py pipeline/geo.pkl /home/claude/
  cp pipeline/{sa,tts,sfx}.py pipeline/lines.json /home/claude/sa/
  cp pipeline/logo_branca.png /mnt/user-data/uploads/17d84e9f-image.png
  pip install --break-system-packages piper-tts cairocffi opencv-python-headless numpy pillow
  baixar voz: https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-pt_BR-faber-medium.tar.bz2 -> copiar pt_BR-faber-medium.onnx(.json) para /home/claude/sa
Fluxo: (1) escrever lines.json (uma fala por item; última = "Curta e siga o perfil.") -> python3 tts.py (gera sa.wav e tm.json)
(2) criar cenas novas em sa.py (modelo: funções S1..S10 com L=Lay(), P()/E() animações, BND = início de cada cena = início das falas em tm.json; evitar conteúdo abaixo de y≈1450 e acima de y≈300 por causa da legenda/logo/zoom da câmera)
(3) conferir quadros: python3 sa/sa.py frames t1,t2,... -> /tmp/sa_sheet.png (olhar)
(4) render em 2 processos: python3 sa/sa.py render /tmp/a.mp4 0 M ; render /tmp/b.mp4 M N ; ffmpeg concat; sfx.py (ajustar eventos); mux com sa.wav + sfx.wav (sfx volume 0.4), -t duração
(5) commit em reels/<nome>.mp4 (git pull --rebase antes; aguardar raw.githubusercontent responder 206) e postar via Windsor: Instagram conta 17841475532917713 (instagram_create_video_post, thumb_offset em ms), YouTube conta 161843 (youtube_upload_video, public, título com #Shorts).
Regras: marca verde #1B4332, logo branca no topo, legenda embaixo, fecho "Curta e siga o perfil", sem CTA de link/curso, sem logos oficiais de terceiros, sem imagens/voz de terceiros; só números verificados em fonte ou marcados como ilustrativos/simulação.


## ATUALIZAÇÃO: voz via ElevenLabs (substitui o piper/tts.py)
O domínio elevenlabsusercontent.com está liberado: dá para baixar áudio por curl.
1. creative_create_flow; creative_generate_speech (voz Brian V4EwucLeOdud0GK978gm, eleven_v4, generations_count 1) com as falas em parágrafos separados por linha em branco (use "..." para pausas); o texto vai em pt-BR por extenso (números por extenso).
2. creative_transcribe_audio (connect_from = node do áudio), depois creative_get_flow_run_status: baixe com curl o mp3 (generation_links.download_url do áudio) para sa/voz.mp3 e o words_download_url para sa/words.json.
3. Salve as falas em sa/lines.json (uma por item, MESMO número de palavras do texto falado) e rode python3 timing.py -> tm.json (tempos de cada fala). BND das cenas = início de cada fala - 0.15.
4. sa.py: cena i = fala i (S0, S1... em FN); ajustar os tempos internos das cenas e sfx.py (eventos relativos a b[i]). Conferir quadros (python3 sa/sa.py frames ...), renderizar em 2 processos com `&` e `wait`.
5. Mux local: ffmpeg -i video -i voz.mp3 -i sfx.wav -filter_complex "[1:a]aresample=44100[n];[2:a]aresample=44100,volume=0.4[s];[n][s]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]" ... -t DURACAO.
Limite: o plano Windsor permite 1 upload no YouTube por dia (Instagram não tem esse limite). Se o upload falhar por limite, registre a linha em pipeline/youtube_pending.txt (caminho|título|descrição) e tente enviar os pendentes antes de cada nova rodada (um por dia).

## REGRAS DE REALISMO E LINGUAGEM (pedido do Borges, 18/12/2026) — LEIA ANTES DE ESCREVER O ROTEIRO
O público é de engenheiros florestais e estudantes. O texto precisa soar como a prática real de campo, sem frases estranhas ao ofício.
- Nunca sugira cenas irreais de campo. Ex.: ninguém sobe em árvore para medir altura; usa-se hipsômetro/clinômetro, trena, suta, fita diamétrica (DAP a 1,30 m), vara/telescópica, laser etc. Em metáforas (como a do vinho), a comparação não pode virar uma prática falsa de campo.
- Use termos técnicos corretos do inventário brasileiro (parcela, unidade amostral, DAP, CAP, altura comercial/total, CV, erro de amostragem, intensidade amostral, estratos, UPA/UT, PMFS, censo ou inventário 100%).
- Se não tiver certeza de uma prática de campo ou norma, pesquise; se continuar em dúvida, simplifique o texto em vez de inventar.
- O Borges se ofereceu para enviar material de apoio (normas, apostilas, exemplos de campo). Se faltar base para um tema, termine o relato final dizendo qual material ajudaria, para ele enviar depois.
- Revise o roteiro final perguntando: "um engenheiro florestal acharia isso estranho ou errado?". Se sim, reescreva antes de gerar a voz.

## CONHECIMENTO DE CAMPO DO BORGES (fonte: ele mesmo, por voz; usar como base, tem prioridade sobre suposições)
### Censo florestal (18/12/2026)
- Faz-se censo normalmente em área de pasto com árvores isoladas, ou em qualquer área de árvores isoladas (não é vegetação de floresta). Nesses casos o ideal é o censo.
- Em área de floresta, o censo também é usado quando a área é muito pequena e se quer medir só as árvores maiores (exemplo dado: acima de 40 cm de DAP), aplicando um filtro por tamanho, o que reduz o número de árvores.
- Localização/identificação das árvores no campo: usa-se GPS para marcar o ponto de cada árvore (confirmado por ele).
- Ainda não confirmado por ele: plaqueta/numeração, quem exige censo por norma, quais dados são anotados por árvore. Se for usar, pesquise ou marque como "em geral".

### Ficha de campo do inventário (ordem usada pelo Borges na última empresa; fonte: ele, por voz, 18/12/2026; versão corrigida por ele)
Algumas colunas são recomendáveis mas não obrigatórias. Sequência:
1. Número da parcela
2. Número da árvore (do indivíduo, dentro da parcela)
3. Número do fuste (quando a árvore tem mais de um fuste: bifurcou antes de 1,30 m; mede-se cada fuste com DAP > 10 cm e anota-se árvore 1 fuste 1, árvore 1 fuste 2 etc.)
4. Nome da espécie
5. DAP (de cada fuste)
6. Altura total
7. Altura comercial
8. Qualidade do fuste, 3 classes: 1 = reto; 2 = meio torto; 3 = quebrado.
9. Qualidade da árvore (sanidade), 4 classes: 1 = sã/boa; 2 = meio avariada; 3 = doente; 4 = morta.
10. Presença de liana (cipó): sim/não
11. Presença de epífita: sim/não (informação importante)
(No censo a localização é por GPS e não há "parcela". Ele pode complementar mais colunas.)
Atenção: a versão anterior que dizia "fuste com 4 classes" foi corrigida por ele: fuste tem 3 classes e a árvore tem 4.

### Quando usar censo (fonte: Borges, por voz, 18/12/2026)
Em floresta nativa a norma/órgão ambiental NÃO costuma pedir censo. O censo é normalmente para áreas de árvores isoladas (pasto, áreas não florestais), onde a norma recomenda. Não afirmar nos vídeos que o censo é exigido em supressão ou plano de manejo de floresta. Se citar a norma, verificar o texto em fonte oficial antes.

### Medição do DAP em casos especiais (fonte: Borges, por voz, 18/12/2026)
- Instrumento: fita métrica (fita diamétrica/CAP) em volta do tronco.
- Árvore inclinada: a fita acompanha o tronco (não se estica na horizontal); mede-se onde o comprimento ao longo do tronco dá 1,30 m.
- Sapopema (raiz tabular) grande que chega a 1,30 m: mede-se ACIMA da sapopema, quando possível.
- Deformação/doença/engrossamento anormal bem na altura do DAP: usar bom senso. Não registrar o valor inflado; medir mais abaixo e usar esse valor, ou medir mais abaixo e descontar cerca de 1 cm.
- É ajuste por senso comum, não regra rígida. Não afirmar em vídeo como norma oficial.

### Parcela de campo: tamanho e demarcação (fonte: Borges, por voz, 18/12/2026; exemplo da empresa onde ele trabalhava, NÃO é padrão de todas)
- Tamanho: segue a IN (instrução normativa) aplicável. Não citar qual IN/artigo sem conferir em fonte oficial. A SEMAS (PA) não exige tamanho padrão de parcela; na prática usa-se 10 m de largura x 50 m de comprimento.
- Ponto da parcela: piquete de madeira com plaquinha com o número da parcela.
- Largura: 5 m para a direita e 5 m para a esquerda do piquete, marcados com barra de cano de PVC (~80 cm).
- Andando ~5 m ao longo da parcela, marca-se mais 5 m para a direita com PVC: delimita a subparcela de 5 x 5 m onde se mede a regeneração (R2).
- No canto inferior direito dessa 5x5 fica a subparcela de 1 x 1 m, com PVCs menores (os 3 cantos restantes, a 1 m).
- Subparcela de 10 x 10 m (os primeiros 10 m): mede o estrato S1.
- Parcela inteira de 10 x 50 m: mede o estrato S2.
- Pendente de confirmar com ele: critério de inclusão de cada estrato (DAP mínimo / altura) de S1, S2, R1, R2 e como a 5x5 e a 1x1 se chamam; terminologia exata. Não inventar os cortes nos vídeos.

### Critérios de regeneração (R1/R2) — NÃO CONFIRMADOS, NÃO USAR EM VÍDEO (Borges, 18/12/2026)
De memória, sem certeza: R1 = sem DAP, herbácea e mudinhas, < 1 m; R2 = < 1,5 m. Ele mesmo disse que não tem certeza e que não é bom colocar. Os cortes de DAP de S1 e S2 também não foram informados. Só usar depois de confirmar na IN/fonte oficial (e não citar números sem isso). Em vídeo, falar apenas de forma geral: subparcelas aninhadas, menores para regeneração, maiores para árvores.

### Altura, acesso e posição das parcelas (fonte: Borges, por voz, 18/12/2026)
**Altura (mata nativa):**
- Na prática a altura é ESTIMADA A OLHO pela equipe experiente. Hipsômetro é o ideal, mas é caro, demorado (anda ~10 m de distância ou mais) e a copa atrapalha. Inventário é feito rápido para render.
- Não mostrar em vídeo a medição com aparelho como se fosse o normal na mata nativa. Pode citar hipsômetro como o instrumento de referência/ideal, deixando claro que em nativa a estimativa é comum.
- Altura comercial: até a primeira bifurcação ou primeiro galho grosso, onde ainda se aproveita tora de madeira comercial (critério um pouco relativo).

**Chegar na parcela:**
- Os pontos são carregados no GPS antes, no escritório. Vai-se de carro/acesso até onde der. Sem trilha, usa-se GPS "ir por ponto" e a bússola dá o rumo; o pessoal que abre a picada (trilha) segue o rumo, desviando de obstáculos e voltando ao rumo.
- Em cada parcela pega-se ponto GPS inicial e ponto final.

**Posição das parcelas (REGRA DE CONTEÚDO, pedida por ele):**
- Na teoria o ideal é sorteio aleatório; na prática não é muito bom. Usa-se QGIS para DISTRIBUIR os pontos de modo a amostrar bem toda a floresta (meio aleatório, meio não).
- Em campo, se o ponto cair em lugar muito ruim ou muito íngreme, desloca-se e instala-se em local melhor.
- NÃO colocar nos vídeos que "na prática não é aleatório" (ele pediu: não é bom falar isso ao público). Também NÃO afirmar que a escolha é puramente aleatória. Falar de forma neutra: pontos distribuídos para representar bem a floresta, definidos em SIG (QGIS) antes de ir a campo.

### Equipamentos de campo por parcela (fonte: Borges, por voz, 18/12/2026; exemplo da empresa dele; segurança/rádio ficam de fora)
- GPS (a bússola é a do próprio GPS)
- Fita métrica de costureira (~1,5 m) para medir o DAP/CAP
- Trena de 50 m (uma ou duas)
- Fitas/trenas já cortadas nos comprimentos de 10 m e 5 m para marcar a parcela
- Pregos, plaquinhas (escreve número da parcela e da árvore) e martelo (para pregar a plaqueta na árvore)
- Ficha de campo e lápis ou caneta
- Facão (equipe da picada)
- Kits por parcela: cano de PVC na quantidade certa + piquete de madeira, amarrados juntos
Nota: no censo, a árvore é identificada por GPS; plaquinha numerada é usada no inventário por parcela.
- Água: uma ou duas garrafas de 5 litros

### Identificação de espécies em campo (fonte: Borges, por voz, 18/12/2026)
- Padrão na região (Pará): as empresas têm um identificador botânico (parabotânico/mateiro experiente) na equipe.
- Em casos raros de não identificar: anota "NI" (não identificada) na ficha, tira foto e coleta o material botânico para fazer a exsicata (amostra prensada e seca, depositada em herbário), para identificar depois e obter o nome.

### Gargalo do pós-campo: ajuste dos dados (fonte: Borges, por voz, 18/12/2026) — bons temas de vídeo
- O que mais dá trabalho é ajustar/consistir os dados de campo: manual, não dá para automatizar nem padronizar totalmente; precisa olhar em detalhe se os dados fazem sentido.
- Equipe esqueceu de marcar o ponto da parcela: olha-se o track do GPS; onde o traçado fica bagunçado (indo de um lado para outro, o GPS "procurando") é onde a equipe parou, e daí se estima o ponto.
- Ajustes iniciais: alturas fora do esperado (estimadas em campo) e nomes de espécie.
- Nomes: ao buscar o nome numa base/lista, às vezes não bate ou a espécie não ocorre na região; pede-se à equipe que reveja a identificação.
- Ele diz que é "o padrão", não algo catastrófico: não dramatizar nos vídeos.

### Conferência dos dados e ferramenta de cálculo (fonte: Borges, por voz, 18/12/2026)
- Os dados da ficha de papel são digitados em Excel; o Excel é a ferramenta de processamento na empresa onde ele trabalhava (R/outro software não mencionado).
- Checagens que ele faz depois de digitar: (1) DAP compatível com o nível/estrato em que a árvore foi lançada; (2) DAP fora da curva/valor absurdo; (3) altura absurda ou erro de digitação; (4) altura comercial maior que altura total (erro comum de digitação); (5) padronização geral dos dados.
- Ainda NÃO respondido: como o volume é calculado (equação ajustada ou fator de forma). Perguntar depois. Não afirmar nos vídeos.
- Regra de conduta: fazer UMA pergunta por vez ao Borges e esperar a resposta.

### Conferência de nomes científicos (fonte: Borges, por voz, 18/12/2026)
- Depois dos DAP/alturas, ele confere os nomes científicos. Antes ele fazia manualmente: pegava os nomes que não estavam na lista de espécies da empresa (nomes novos) e verificava no Flora e Funga do Brasil (Reflora) se o nome era válido ou sinônimo antigo, já alterado. Hoje ele já AUTOMATIZOU esse processo (detalhe de como ainda não informado).
- Bom tema de vídeo: nome científico desatualizado/sinônimo e checagem no Reflora (verificar o nome oficial do site antes de citar).

### Volume (fonte: Borges, por voz, 18/12/2026; referência confirmada por busca)
- O volume sai de EQUAÇÃO VOLUMÉTRICA AJUSTADA (não fator de forma), feita no Excel. Ele lembra (sem certeza) que é a de "Rollin et al. 2006", disponibilizada pelo ICMBio e muito usada para floresta nativa.
- Referência real encontrada: ROLIM, S.G.; COUTO, H.T.Z.; JESUS, R.M.; FRANÇA, J.T. (2006). Modelos volumétricos para a Floresta Nacional do Tapirapé-Aquirí, Serra dos Carajás (PA). Acta Amazonica 36(1): 107-114. Baseada em 55 árvores cubadas (DAP, altura comercial do fuste, volume do fuste); modelos logarítmicos. O sobrenome correto é ROLIM (não Rollin).
- Não citar os coeficientes da equação nem afirmar que é "a mais usada" sem abrir o artigo (acta.inpa.gov.br/fasciculos/36-1/PDF/v36n1a13.pdf). Pode dizer genericamente que usa-se equação volumétrica ajustada para floresta nativa, e que o ideal é a local.

### Expansão para hectare (fonte: Borges, por voz, 18/12/2026)
- Simples: regra de três pela área da parcela. Parcela de 10 x 50 m = 500 m² = 0,05 ha. Exemplo dele: 5 m³ na parcela -> 5 / 0,05 = 100 m³/ha. (Na fala ele disse "0,5 ha" por engano; o correto é 0,05 ha.) Para o total da área, extrapola-se pelo hectare. Sem fator de expansão complicado.
- Exemplos em vídeo: usar 0,05 ha para 10x50 e marcar números como ilustrativos.

### Erro amostral na planilha (fonte: Borges, por voz, 18/12/2026)
- Tudo vai numa aba específica de erro amostral no Excel. Puxa os volumes por parcela, já DESCONSIDERANDO outliers (escore Z > 3 ou < -3; ele falou "parcelas/árvores", não ficou claro se o filtro é por parcela ou por árvore — não afirmar qual nos vídeos).
- Em seguida calcula média, variância, desvio padrão, coeficiente de variação, até chegar ao erro amostral.
- Limite de erro exigido (ex.: 10%) e probabilidade: ele não confirmou; verificar na norma antes de citar.
- Confirmado por ele: limite de erro amostral é 10% (padrão). Ainda não confirmou a probabilidade (ex.: 90% ou 95%) nem o texto da norma; não citar o artigo/IN sem conferir.

### Outliers: por árvore (fonte: Borges, por voz, 18/12/2026) — esclarece a nota anterior
- O escore Z (|Z| > 3) é calculado POR ÁRVORE, não por parcela. Retirar uma parcela inteira é difícil e não é o padrão.
- As árvores outliers são desconsideradas SÓ no cálculo do erro amostral; continuam no inventário todo (volume total etc.).
- O relatório informa isso de forma bem destacada: "árvores outliers foram desconsideradas para fins de erro amostral".

### Quando o erro passa de 10% — PONTO DELICADO, SÓ CONTEXTO INTERNO, NÃO USAR EM VÍDEO (Borges, 18/12/2026)
- Ele próprio sinalizou que é um ponto delicado. Não publicar, não ensinar como "truque", não sugerir que se ajusta critério para bater o erro.
- Realidade de empresa: voltar ao campo para instalar mais parcelas bagunça o cronograma; só em casos extremos. Normalmente já se instala parcela suficiente para bater o erro (planejamento prévio da suficiência).
- Quando não bate de primeira, às vezes revisa-se o critério de outlier (ex.: |Z| > 8 em vez de 3), o que reintroduz árvores de volume alto e reduz a diferença entre parcelas -> menor variância -> menor erro.
- Nos vídeos: pode-se dizer apenas o que é correto e neutro: o erro depende da variância entre parcelas; mais parcelas ou menor variabilidade reduzem o erro; o ideal é planejar o número de parcelas antes do campo (ligado ao vídeo de suficiência amostral). O critério de outlier deve ser declarado no relatório.

### Ideia de gancho: erro de leigo "parcelas são proporcionais à área" (fonte: Borges, por voz, 18/12/2026)
- Equívoco comum: "se em 10 ha preciso de 30 parcelas, em 20 ha preciso de 60 e em 40 ha, 120". NÃO é diretamente proporcional.
- Explicação correta (conferir antes de publicar): o número de parcelas depende da variabilidade da floresta (CV) e do erro admitido, n = t²·CV²/E²; a área só pesa através da correção de população finita, então depois que a área é grande, dobrar a área quase não aumenta n (tende a estabilizar). Áreas pequenas é que mudam mais. Usar números ILUSTRATIVOS (simulação) e deixar claro.
- Ele ainda estava pensando em outros equívocos; perguntar de novo depois (uma pergunta por vez).
- Exemplo do Borges (ilustrativo, "só para dar uma ideia"): se em 20 ha precisou de 60 parcelas, em 40 ha talvez só 70, 75 ou 80 no máximo; não dobra para 120. Usar assim, marcado como exemplo ilustrativo (não como regra nem dado real).
- Ressalva dele: os números acima NÃO são padrão; depende da heterogeneidade da floresta (o que influencia o erro é a variação do volume entre parcelas). Com número alto de parcelas já se tem boa margem de área: ex. 120 parcelas em 200 ha podem bastar também para 600 ha, "para fins de erro". Sempre marcar como exemplo ilustrativo e dizer que depende da variabilidade.

## NOVAS REGRAS DE VARIEDADE E AVISO (pedido do Borges em 19/12/2026, depois de ver o vídeo das 19h)
Ele achou os vídeos REPETITIVOS (mesma entrada, mesmo gancho, mesmo tipo de conteúdo). Regras obrigatórias a partir de agora:

**Ganchos/entradas (variar sempre; metáfora no máximo 1 a cada 4 vídeos).** Alternar entre: pergunta provocativa; número surpreendente (verificado ou marcado como simulação); "você aprendeu errado" (mito x fato); cena de campo ("6h da manhã, ponto 14 do GPS..."); resultado primeiro (mostrar o final e voltar); desafio/adivinhação ("quantas parcelas? chuta"); comparação lado a lado; contagem/lista ("3 erros de ficha..."); problema real de escritório ("o ponto da parcela sumiu, e agora?"); metáfora. Registrar o tipo usado em pipeline/hooks_usados.txt (uma linha: data|slug|tipo de gancho|abertura visual) e NÃO repetir o tipo de gancho nem a abertura visual dos 3 últimos vídeos.

**Visual (variar entre vídeos).** Usar mapas (mapa esquemático desenhado em código com parcelas surgindo, pan e zoom da câmera), zoom in/out de verdade, tela dividida, comparação lado a lado, contador animado, gráfico de tipo diferente (barras, dispersão, linha, mapa de calor), linha do tempo, tabela/ficha de campo animada, vista de cima de parcela 10x50 com subparcelas. Não repetir a mesma sequência de cenas do vídeo anterior; mudar a cor de destaque (mantendo fundo verde escuro e marca #1B4332), o layout da abertura e o ritmo. Sem imagens de satélite, tiles de mapa ou logos reais (bloqueados/licença): desenhar tudo em código.

**Conteúdo (variar formato).** Alternar: mito x verdade; passo a passo de campo; simulação; erro comum de campo ou de digitação; comparação de métodos (censo x amostragem); "como se faz de verdade" (usar o conhecimento de campo do Borges acima); caso numérico ilustrativo. Inventário continua o foco, mas usar os temas de campo que ele passou (ficha, DAP em casos especiais, parcela e subparcelas, achar o ponto pelo track, nomes científicos/Reflora, erro amostral) e outras áreas ambientais ~1 em 3.

**Aviso ao Borges (toda vez).** Depois de publicar cada vídeo, NOTIFICAR o Borges (SendUserMessage e/ou PushNotification, se disponíveis; senão a frase final da rodada) com: título/tema, tipo de gancho usado, link do Instagram, link do mp4 (https://raw.githubusercontent.com/sylvsolutions99/sylv-videos/main/reels/<slug>.mp4) e o status do YouTube (publicado ou na fila). Ele assiste e dá o retorno/aval; se pedir ajuste, aplicar nos próximos. A publicação continua autônoma (não esperar aprovação), porque ele autorizou e há horários fixos.

## DESEMPENHO DOS VÍDEOS (análise de 19/12/2026, Windsor; baixa confiança: poucos vídeos, conta pequena)
Instagram (views | curtidas | salvos | compartilh.): hipsométrica altura x DAP 2979|201|60|12; inventário parte 1 (níveis de inclusão/DAP) 2712|178|59|32; Flona/mineração 1681|84|20|13; subparcelas parte 2 1522|72|20|14; fator de forma 1421|62|9|5; área basal 1399|65|22|7; carbono 1321|75|27|6; planilha 1133|47|20|8; valoração 514|24|11|5; fotossíntese 473|24|4|1; suficiência (vinho) 351|28|4|1; censo florestal 363|15|1|1 (os dois últimos são os mais recentes, tiveram pouco tempo).
YouTube (7 vídeos): 11 a 80 views; melhor: fotossíntese (80 views, 4 likes); retenção maior em parte 1 (60%) e Flona (60%).
Hipóteses (NÃO são fatos): (1) temas práticos de medição e de norma do inventário (altura/DAP, níveis de inclusão) geram mais salvamentos e compartilhamentos que temas gerais (fotossíntese, valoração); (2) a série em partes e o tema normativo (parte 1) puxou compartilhamentos; (3) vídeos recentes ainda não acumularam views, então não concluir sobre censo e suficiência; (4) o Instagram rende 30x mais views que o YouTube nesta conta. Usar como orientação leve: priorizar medição prática e "como se faz de verdade", e varie o resto.

## MODELO VISUAL 1 (Borges, 19/12/2026): reel @geoglobe_tales "Dingo Fence" (346 mil curtidas)
Técnicas observadas (usar a ideia, NUNCA copiar imagens de satélite/mapas de terceiros; desenhar em código):
- Abertura em visão ampla (continente) e zoom contínuo e suave até o ponto de interesse (zoom "infinito" em 3 níveis: região -> área -> detalhe).
- Lupa (círculo com aro e mão) passando sobre o mapa e revelando o detalhe ampliado dentro dela; depois a lupa some e a imagem inteira vira o detalhe.
- Seta branca desenhada à mão + rótulo manuscrito ("Fence") apontando o objeto; ícone ilustrativo pequeno (cobra) como "contexto".
- Legenda palavra a palavra (1-3 palavras), centralizada, grande, trocando rápido (ritmo de fala).
- Um único fluxo de câmera, sem cortes: a virada é o zoom, não o corte.
- Para o Sylv: aplicar lupa sobre parcela/mapa esquemático, zoom em níveis (área -> talhão -> parcela -> árvore), seta + rótulo manuscrito, legenda curta palavra a palavra.

## PRÓXIMO VÍDEO PLANEJADO (Borges, 20/12/2026): "Onde fica o track do GPS e como extrair"
Origem: comentário do @sergi0_jr ("Onde fica o arquivo track?") no vídeo ponto-parcela-track. O Borges quer o vídeo.
- Equipamento da equipe: Garmin "mais padrão" (modelo exato AINDA NÃO confirmado; perguntar ao Borges, 1 pergunta).
- Ele extrai pelo GPS TrackMaker (software brasileiro; baixa tracks/waypoints de Garmin por USB e salva em vários formatos, inclusive GPX).
- Fatos verificados (manuais Garmin): o aparelho grava o track atual; é preciso SALVAR o track (Track Manager > Current Track > Save Track) senão ele pode ser sobrescrito/limpo; há arquivamento automático (Auto Archive); tracks salvos ficam em GPX/Archive conforme o modelo; ao conectar por USB dá para copiar os arquivos; GPX é padrão de intercâmbio aberto no QGIS e Google Earth.
- NÃO afirmar pasta exata sem confirmar o modelo (varia: Garmin\GPX, Garmin\GPX\Archive, NewFiles...).
- Estrutura sugerida: gancho de pergunta/erro de campo ("perdeu o track da equipe?"), aparelho esquemático desenhado em código, zoom na tela do Garmin, passos 1-2-3 (salvar, conectar, extrair no TrackMaker), abrir no mapa. Usar efeito lupa/zoom do modelo visual 1. Não usar logos nem telas reais de terceiros (desenhar esquemático).
- Postar só após o aval do Borges (ele quer validar os vídeos novos por enquanto).

## MUDANÇA DE PROCESSO (Borges, 21/12/2026)
- A partir de agora os vídeos são gerados pelo Claude Code (não mais pelas rotinas das 7h/12h/19h, que foram pausadas).
- NENHUM vídeo é publicado sem o aval do Borges: gerar, enviar o arquivo para ele, ele faz considerações, só então publicar (Instagram via Windsor; YouTube via Windsor, 1 upload/dia, excedente em pipeline/youtube_pending.txt).
- Comentários/respostas em redes também só com aprovação prévia do texto.
- Antes de começar: ler este README inteiro (regras de segurança, estilo, o que NÃO dizer, hooks_usados.txt, modelos visuais).
- Voz: ElevenLabs (Brian V4EwucLeOdud0GK978gm, eleven_v4). Cena/transição/SFX: ver pipeline/sa_track2.py e sfx_track.py como exemplo atual.
- Em espera: reels/ponto-parcela-track.mp4 no YouTube (Borges quer validar); vídeo Mosaico de Carajás (aguardando delimitações; enviar para aprovação antes de postar).
