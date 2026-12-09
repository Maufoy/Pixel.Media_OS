# Instalar o fluxo de motion em outra máquina

Leva uns 30 minutos na primeira vez. No fim, o `verificar.ps1` (Windows) ou o `verificar.sh` (Mac) tem que mostrar tudo OK.

Nada aqui pede senha ou chave de API no chat. Cada pessoa entra na própria conta pelas telas oficiais (Claude, Higgsfield).

---

## 0. Pegar a mesma versão do kit (Git)

A pasta Pixel Media é um repositório Git. É isso que garante que os dois computadores usam **a mesma versão** do guia, dos modelos e das ferramentas. O OneDrive copia arquivos, mas não diz qual versão é a boa e cria conflito quando duas máquinas editam ao mesmo tempo.

1. Instale o Git: `winget install Git.Git` (Mac: `brew install git`).
2. Na máquina nova, baixe o repositório (repositório privado da Pixel no GitHub: `Maufoy/Pixel.Media_OS`):
   ```powershell
   git clone https://github.com/Maufoy/Pixel.Media_OS.git "$env:USERPROFILE\Documents\Pixel Media"
   ```
3. Antes de começar um vídeo: `git pull` (pega o que mudou). Depois de aprovar uma mudança no kit: `git add`, `git commit` e `git push`.

Os vídeos pesados (MP4 de saída, locução, música, efeitos) ficam fora do Git (`.gitignore`) e continuam no OneDrive. Só os **exemplos aprovados** entram, porque são a régua de qualidade.

---

## 1. Programas

| Programa | Para quê | Windows | Mac |
|---|---|---|---|
| Node 22 ou mais novo | Roda a skill e o HyperFrames | `winget install OpenJS.NodeJS.LTS` | `brew install node` |
| ffmpeg e ffprobe | Áudio, mixagem e o MP4 final | `winget install Gyan.FFmpeg` | `brew install ffmpeg` |
| Python 3 com numpy | `colocar-efeitos.py` | `winget install Python.Python.3.12` e depois `python -m pip install numpy` | `brew install python` e depois `python3 -m pip install numpy` |
| agent-browser | Captura as telas reais do quiz | `npm install -g agent-browser` e depois `agent-browser install` | igual |
| Claude | Quem conduz o fluxo | App Claude para desktop (aba Code) ou `npm install -g @anthropic-ai/claude-code` | igual |

Depois de instalar, **feche e abra o terminal** para ele achar os programas novos.

> **Windows:** o comando `python3` pode ser um atalho falso da Microsoft Store, que abre a loja em vez de rodar o Python. Use sempre `python`.

## 2. A skill motion-director (obrigatória)

Ela monta, renderiza e critica o vídeo. **Não precisa instalar:** ela vem com o repositório, em `.claude/skills/motion-director/`, junto com a galeria de movimentos e temas. Abriu a pasta Pixel Media no Claude Code, ela já aparece.

> Se este computador tiver uma cópia antiga em `~/.claude/skills/motion-director`, apague essa cópia: com duas, não dá para saber qual o Claude usa.

## 3. HyperFrames e o Chrome dele

O HyperFrames renderiza o vídeo quadro a quadro. A versão é fixa, **0.8.188**, e a skill baixa ela e o Chrome próprio dela:

```powershell
cd ".claude\skills\motion-director"; node scripts/check-setup.mjs --fix
```

Dentro do projeto, a skill guarda as marcas em `marca/motion/brands/` (ajuste nosso em `scripts/lib.mjs`). A variável `MOTION_DIRECTOR_HOME`, se existir, tem prioridade. Os prints das marcas (`shots/`, `capture/`) não vão para o Git: num computador novo, rode a captura da marca de novo se precisar das telas.

## 4. Plugins opcionais

Não são necessários para fazer o vídeo, mas ajudam em fases do fluxo. No Claude Code, instale pelo comando `/plugin`. No app, use o catálogo de plugins.

| Plugin | Para quê | Como instalar |
|---|---|---|
| `watch` | Assistir a vídeos de referência (YouTube ou arquivo) | `/plugin marketplace add bradautomates/claude-video` e depois `/plugin install watch@claude-video` |
| `ad-creative`, `copywriting`, `ads` | Ângulos, ganchos e texto do anúncio na Meta | Procure pelo nome no catálogo de plugins do Claude |

## 5. Conta do Higgsfield (voz, música e efeitos)

Voz, música e efeitos saem do Higgsfield, **com a conta de quem está fazendo o vídeo**:

1. Crie ou use uma conta no Higgsfield, com créditos.
2. No Claude, vá em **Configurações > Conectores**, adicione o Higgsfield e entre com essa conta. O login é na tela do Higgsfield, nunca no chat.
3. Custos aproximados:

| O quê | Modelo | Custo |
|---|---|---|
| Uma fala na voz clonada | `text2speech_v2`, variante `elevenlabs` | ~0,15 crédito |
| Uma música de 16,5s | `elevenlabs_music_v2_5` | ~2,5 créditos |
| Clonar uma voz | `create_voice_from_confirmed_audio` | poucos créditos, uma vez só |
| Efeito da Epidemic Sound | `download_sound_effect` | sai da cota de downloads do plano, não dos créditos |

Um anúncio novo custa uns 3 créditos: 3 falas novas e 1 música.

## 6. A voz (uma por conta)

A voz clonada **fica na conta que clonou**. O ID da voz do dono (`a912e5cd-a574-4932-8915-d21cfa9e3ab0`, "Minha voz estúdio (pt-BR)") **só funciona na conta do dono**. Em outra conta:

1. Grave de 1 a 2 minutos de fala natural, num lugar quieto e com microfone bom. Salve em WAV ou MP3, de preferência a 48 kHz. Gravação abafada vira voz abafada.
2. Peça ao Claude: "clona a minha voz com este arquivo". Ele faz `media_upload`, envia o arquivo, `media_confirm` e `create_voice_from_confirmed_audio`. Logo depois de clonar, às vezes o Higgsfield diz "not ready": é só tentar de novo em um minuto.
3. Anote o novo ID no `CLAUDE.md` desta pasta, na linha da voz.
4. As falas saem com `text2speech_v2`, variante `elevenlabs`, `sample_rate` **48000**. O padrão é 24000, que abafa.

**Regras:** clone só a sua voz, ou a do dono **com o consentimento dele**. Nunca clone a voz de clientes ou de pessoas que aparecem em vídeos de clientes.

## 7. Conferir

```powershell
powershell -ExecutionPolicy Bypass -File marca\motion\verificar.ps1
```

No Mac: `bash marca/motion/verificar.sh`

Tudo OK? Siga para o `FLUXO.md`.
