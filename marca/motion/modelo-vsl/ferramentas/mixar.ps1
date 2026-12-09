# Mixa música + efeitos + voz e coloca a trilha no vídeo renderizado.
# Uso (dentro da pasta do projeto):
#   powershell -File ferramentas\mixar.ps1 -Musica sound\musica.mp3 -Efeitos sound\sfx.wav -Voz locucao\vo.wav -Video out\render.mp4 -Saida out\final-9x16.mp4
# Precisa de ffmpeg no PATH. Duração do filme: 16,533 s (mude -Duracao se o filme for outro).
param(
  [Parameter(Mandatory)] [string]$Musica,
  [Parameter(Mandatory)] [string]$Efeitos,
  [Parameter(Mandatory)] [string]$Voz,
  [Parameter(Mandatory)] [string]$Video,
  [Parameter(Mandatory)] [string]$Saida,
  [double]$Duracao = 16.533
)
$ErrorActionPreference = "Stop"
$fade = [math]::Round($Duracao - 0.933, 3).ToString([cultureinfo]::InvariantCulture)
$dur = $Duracao.ToString([cultureinfo]::InvariantCulture)
$mix = [IO.Path]::ChangeExtension($Saida, ".mix.wav")

# aresample depois de cada loudnorm (ele sai a 192 kHz) e apad na voz: sem isso o sidechain terminava antes e a música sumia no fim.
# 1. mix: cada faixa é nivelada antes (música -18, voz -15, efeitos -9 dB) para a voz ficar na frente;
#    a música abaixa sozinha quando a voz fala (sidechain); volume final -14 LUFS.
#    A música repete se for mais curta que o filme (peça ao gerar uma faixa de pelo menos 17 s).
$filtro = "[0:a]aresample=48000,atrim=0:$dur,afade=t=out:st=${fade}:d=0.93,loudnorm=I=-18:TP=-3:LRA=11,aresample=48000[mu];" +
          "[1:a]aresample=48000,volume=-9dB[s];" +
          "[2:a]aresample=48000,loudnorm=I=-15:TP=-2:LRA=7,aresample=48000,apad,asplit=2[vk][v];" +
          "[mu][vk]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=250[m];" +
          "[m][s][v]amix=inputs=3:weights='1 1 1':normalize=0,loudnorm=I=-14:TP=-2.5:LRA=11,alimiter=limit=0.8"
ffmpeg -y -loglevel error -stream_loop -1 -i $Musica -i $Efeitos -i $Voz -filter_complex $filtro -ar 48000 -t $dur $mix
if ($LASTEXITCODE) { throw "falhou a mixagem" }

# 2. a trilha substitui o áudio do render; -1,8 dB deixa o pico abaixo de -1 dBTP
ffmpeg -y -loglevel error -i $Video -i $mix -map 0:v -map 1:a -c:v copy -af "volume=-1.8dB" -c:a aac -b:a 192k -shortest $Saida
if ($LASTEXITCODE) { throw "falhou o remux" }

# 3. medição (o alvo é cerca de -14 LUFS e pico abaixo de -1 dB)
$ErrorActionPreference = "Continue"  # o ffmpeg escreve a medição no stderr
ffmpeg -hide_banner -i $Saida -af ebur128=peak=true -f null - 2>&1 | ForEach-Object { "$_" } | Select-String -Pattern "^\s+(I:|Peak:)" | Select-Object -Last 2
Write-Host "pronto: $Saida"
