# Aprendendo de Cedo — pipeline de clipes musicais infantis (autônomo)

Canal infantil do Borges no YouTube, público de 4 a 12 anos. Formato decidido em 18/12/2026 a partir dos modelos
que ele mandou (clipes musicais infantis com personagem animado): **música ORIGINAL curta, cantada, com a Bia Broto
animada e legenda karaokê**. Vertical 1080x1920 (Shorts), 60 a 90 s de música + fecho falado.
Exemplo aprovado como base: `infantil/videos/agua-sol-terra.mp4` (cena em `cena_exemplo_agua_sol_terra.py`).

## Identidade
- Personagem: **Bia Broto**, brotinho verde com duas folhas redondas, rosto alegre (desenhada por `bia()` em `bia_lib.py`).
  Sempre a mesma; pode ganhar acessórios simples (flor, chapéu, óculos) desenhados no código.
- Voz da Bia nas falas: ElevenLabs voice_id `HReOQZPV9tH5iTEnSbGo` (Bianca, jovem brasileira), modelo eleven_v4.
- Fecho falado em TODO vídeo: "Pronto! Agora você está um por cento mais inteligente!" (na legenda: "1%"),
  com o selo "+1%" (`badge`) e confete.
- Marca d'água: `marca_icone.png` no canto superior direito (`watermark()`), já incluída no frame.
- Cores: céu azul, grama #6BCB4F, solo marrom, verde #2E7D32 nos contornos; fonte Poppins Bold.
- YouTube: sempre made_for_kids TRUE. Nada de pedir curtida/inscrição, propaganda, nada assustador.

## Passo a passo
1. Setup: `pip install --break-system-packages cairocffi` (ffmpeg já existe). Trabalhe em /home/claude/kid:
   `mkdir -p /home/claude/kid && cp pipeline/infantil/{bia_lib.py,marca_icone.png} /home/claude/kid/`.
2. Tema: escolha um tema NOVO (veja `infantil/temas.txt`). Alterne: natureza/ciências, números, cores, letras/vogais,
   bichos, corpo humano, hábitos (escovar dentes, lavar as mãos, dormir), estações/clima, formas, dias da semana.
   Conteúdo sempre verdadeiro (confira fatos de ciência com WebSearch se tiver dúvida).
3. Letra (pt-BR, original): 2 estrofes de 4 versos + refrão de 4 versos repetido 2x + final curto. Versos curtos,
   rimas simples, refrão que ensina o tema. Uma frase por verso terminando em pontuação.
4. Música: `creative_create_flow`, depois `creative_generate_in_flow` com node_type music, model eleven_music_v2_5,
   generations_count 1, prompt = descrição do som (ex.: "Cheerful Brazilian children's song, about 70 seconds, sung in
   Brazilian Portuguese by a bright, sweet young female voice with clear diction. Bouncy pop for kids ~110 BPM,
   ukulele, glockenspiel, hand claps, playful bass and soft drums; simple catchy melody, very clear lyrics...")
   + "\n\nLyrics:\n[Verse 1]...[Chorus]...". Varie instrumentos/ritmo entre clipes (marchinha, forró infantil, reggae
   leve, pop, ciranda) para não ficarem iguais. Custo ~450 créditos.
5. Fecho: `creative_generate_speech` (mesmo flow, voice HReOQZPV9tH5iTEnSbGo, eleven_v4, generations_count 1):
   "[excited] Pronto! Agora você está um por cento mais inteligente!" (~32 créditos; o resultado já traz `words`).
6. Transcrição: `creative_transcribe_audio` com connect_from = node da música (~385 créditos), depois
   `creative_get_flow_run_status`. CONFIRA que o texto transcrito bate com a letra. Baixe com curl (domínio
   elevenlabsusercontent.com liberado): o mp3 da música (`media[].url`) -> musica.mp3, o da fala -> fecho.mp3,
   e o `words_download_url` -> words.json. Salve as palavras do fecho em fecho_words.json (lista com text/start/end;
   troque "um por cento" por um item "1%").
7. Cena: copie `cena_exemplo_agua_sol_terra.py` para `cena_<slug>.py` e reescreva `draw_frame(ctx, t)` para o tema,
   usando os tempos das palavras (`W_('palavra', n)`). Ferramentas em bia_lib: sky, clouds, ground, sun, cloud, rain,
   drop, soil_mound, flower, star, note, confetti, badge, card (placa com palavra/número/cor), seed, roots, bia,
   caption (karaokê), singing (boca), watermark. Para temas novos (bichos, números, cores...) crie funções novas de
   desenho simples e fofas no próprio arquivo da cena (ou em bia_lib se forem reaproveitáveis) — nunca use imagens
   de terceiros nem personagens conhecidos. Regras de layout: personagem em X=540 no chão (GROUND=1150), escala
   BS=1.45; elementos de ensino no céu (y 200–700); legenda fica em CAP_Y=1395 (não ponha nada importante abaixo
   de 1150 nem acima de y=150); a cada verso deve haver uma imagem que mostre o que está sendo cantado.
8. Conferir: `python3 cena_<slug>.py sheet t1,t2,...` (12 a 16 tempos cobrindo todo o clipe) -> /tmp/sheet.png e
   OLHE. Corrija sobreposições de texto, elementos cortados e ícone escondido atrás da Bia.
9. Render em 2 processos: `python3 cena_<slug>.py render /tmp/a.mp4 0 M & python3 cena_<slug>.py render /tmp/b.mp4 M DUR & wait`,
   concat (ffmpeg -f concat), e mux:
   `ffmpeg -i v.mp4 -i musica.mp3 -i fecho.mp3 -filter_complex "[1:a]aresample=44100[m];[2:a]aresample=44100,adelay=MS|MS,volume=1.3[f];[m][f]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t DUR out.mp4`
   (MS = início do fecho em ms = duração da música + 300). Confira 3–4 quadros do mp4 final e o ffprobe.
10. Salvar em `infantil/videos/<slug>.mp4`, adicionar linha em `infantil/temas.txt` (slug | tema | data), commit/push.
11. Publicar pelo BUFFER (gratuito; o Windsor só permite 1 envio de YouTube por dia e esse fica para a Sylv):
    organização Buffer `6b254fc6464ba73689777e5c`, canal YouTube "Aprendendo de cedo" `6b255025b77058c0401149b9`
    (NUNCA os canais da Sylv: `6b25505cb77058c040114c90` YouTube e `6b2550a7b77058c040115051` Instagram).
    a) `upload_asset` com url = raw.githubusercontent.com/sylvsolutions99/sylv-videos/main/infantil/videos/<slug>.mp4
       (depois do push; se vier status processing, confira com `list_assets` até ready);
    b) `create_post`: channelId acima, schedulingType automatic, mode shareNow, text = descrição curta para os pais +
       3 hashtags (#musicainfantil #aprendendodecedo #biabroto), assets [{video:{id}}], metadata.youtube =
       {type: short, title: "<Tema> 🌱 Música Infantil #Shorts", categoryId: "10", madeForKids: true, privacy: public}.
    O vídeo com o título/legenda primeiro publicado foi "Água, Sol e Terra" (18/12/2026, status sent).
    Se o Buffer falhar (canal desconectado, limite), adicione `caminho|título|descrição` em `infantil/youtube_pending.txt`
    e tente o item mais antigo da fila antes do próximo vídeo.
    **Limite descoberto em 19/12/2026:** este canal YouTube no Buffer aceita só ~1 post a cada 24 h (erro "The daily
    posting limit for this channel has been reached"). Se o shareNow der esse erro, NÃO apague nem crie outro post:
    use `edit_post` no mesmo post com mode customScheduled e dueAt no primeiro horário livre (≥ 24 h depois do último
    post enviado/agendado do canal, veja `list_posts` com status sent/scheduled) e registre abaixo. Itens já agendados
    assim não vão para `youtube_pending.txt`.
    Agendados no Buffer (não reenviar):
    - cores-do-arco-iris | post 6b2667e84d1fecd24aa701ba | 2026-12-19 12:45 (BRT)
    - contando-ate-dez | post 6b2675cf87352906be218c7a | 2026-12-20 12:45 (BRT) (criado direto como customScheduled, sem tentar shareNow, pois o limite já era conhecido)
    - as-vogais | post 6b268449f5ecdd771cc65ffe | 2026-12-21 12:45 (BRT) (customScheduled direto)
    - lavar-as-maos | post 6b27b94f544619e160025a4e | 2026-12-22 13:15 (BRT) (remarcado em 21/12)
    - cinco-sentidos | post 6b27c72b425e7504c4a31a98 | 2026-12-23 13:45 (BRT) (remarcado em 21/12)
    - sons-dos-bichos | post 6b27d5e6ba690c34a1499d73 | 2026-12-24 14:15 (BRT) (remarcado em 21/12)
    - contando-ate-dez | post 6b2675cf87352906be218c7a | 2026-12-25 14:45 (BRT) (FALHOU em 20/12 com "daily posting limit"; remarcado em 21/12)
    - as-formas | post 6b290a86ef20f70279a8722b | 2026-12-26 15:15 (BRT) (customScheduled direto)
    - dias-da-semana | post 6b2918b9757db72e6df97010 | 2026-12-27 15:45 (BRT) (customScheduled direto)
    **Regra (21/12):** o limite é de 24 h corridas contadas do envio anterior (que sai ~30 s depois do horário). Por isso
    o contando-ate-dez (20/12 12:45, exatamente 24 h depois do cores) falhou. Agende sempre o próximo post 24 h **+ 30 min**
    depois do último agendado do canal, e confira em `list_posts` se algum ficou com status error (remarque-o com edit_post).

Dica (19/12, As Vogais): no prompt da música escreva as letras sozinhas com acento (Á, É, Í, Ó, Ú) — sem isso o modelo
cantou "I de elefante"; a cena `cena_as-vogais.py` tira o acento na legenda. A 2ª tomada teve 10 s de introdução a
mais, cortados com `ffmpeg -ss 10` + fade-in (palavras deslocadas -10 s).

Dica (20/12, Lavar as Mãos): a música veio com 22 s de introdução; cortada com `ffmpeg -ss 19.5` + fade-in. A transcrição
saiu 484 créditos (88 s de áudio). O download do words.json deu 403; as palavras vêm também em `transcripts[].words`.

Dica (20/12, Cinco Sentidos): mesmo pedindo "very short intro", a música veio com 20,5 s de introdução (cortada com
`ffmpeg -ss 18.0` + fade-in). O words.json baixou normalmente (200). Cuidado com `W_()`: palavras repetidas em
estrofes diferentes (vejo, escuto, provo) precisam do índice n certo.

Dica (20/12, Sons dos Bichos): a música PULOU a 2ª metade da estrofe 1 (cachorro) e pôs 20 s instrumentais no lugar
(a transcrição tinha um buraco de 3,9 a 24,5 s; transcrevi só o trecho para confirmar que era instrumental, +113 créditos).
Corrigido sem gerar de novo: corte de 48 batidas (librosa beat_track) com acrossfade 0,3 s e o cachorro entrou na animação
do intervalo. A transcrição ouviu "Muá, muá" onde se canta "Muuu, au au" (mesmo som); a legenda usa a letra. Se precisar
de URL pública para um trecho, o branch `tmp-audio-check` foi criado para isso (o proxy não deixa apagar branch; pode
ser apagado à mão).

Avisos ao Borges (registre aqui para não repetir; problemas que continuam iguais só se avisa na rodada das 8h10):
- 2026-12-21 9h10: nada novo (créditos ~5,1 mil após Dias da Semana; fila do Buffer até 27/12). Sem aviso.
- 2026-12-21 8h10: créditos ElevenLabs ~6,1 mil após As Formas (~6 clipes, acabam ~22–23/12; renovação 04/01/2027);
  fila do Buffer 1/dia (agendado até 26/12); contando-ate-dez falhou em 20/12 pelo limite e foi remarcado para 25/12.
- 2026-12-20 10h10: créditos ElevenLabs ~10,2 mil (dá ~11 clipes, acaba ~24/12; renovação só em 04/01/2027) e fila do
  Buffer com 1 post/dia enquanto se produz 3/dia (agendado até 24/12).

Dica (21/12, As Formas): forró infantil (sanfona, triângulo, zabumba) saiu com letra perfeita, mas 26 s de introdução
(cortada com `ffmpeg -ss 23.5` + fade-in); música total 94 s -> transcrição 517 créditos. A Bia ocupa y≈440–760 entre
x≈300–880: ponha os elementos de ensino em y 150–430 (ou nas laterais x<300 / x>880) e desenhe a Bia ANTES deles.

Dica (21/12, Dias da Semana): marchinha (metais, caixa, tuba) saiu com letra certa e só 8 s de introdução (cortada com
`ffmpeg -ss 6`), mas com 8 s instrumentais entre a estrofe 1 e o refrão (animados com cartões "?" e notas). A transcrição
ouviu "tocar" onde se canta "contar"; legenda usa a letra. Refrão com 7 dias quebrado em 2 linhas de legenda (`_split`).

Custo por clipe ≈ 870 créditos ElevenLabs (música 450 + transcrição 385 + fala 32).
