# Pipeline de Reels Sylv (autônomo)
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
