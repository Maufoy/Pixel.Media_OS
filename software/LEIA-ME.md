# Software da Pixel

Os sistemas próprios da Pixel (dashboard de anúncios, painéis, automações) moram aqui, **um por pasta**, e **cada um tem o seu próprio repositório Git**, separado do repositório da agência.

| Pasta | O que é | Repositório |
|---|---|---|
| `ads-dashboard/` | Dashboard de contas e campanhas da Meta (Python). Roda daqui desde 09/12/2026 (atalho do menu Iniciar aponta para cá); `Documentos/Ads Dashboard` ficou só como backup | `github.com/Maufoy/meta-ads-manager` (privado) |
| `operacao/` | **Planejado.** Stack Docker de operação: Twenty CRM (vai substituir a Central Pixel Media), Chatwoot + Evolution API, n8n, Postiz e Cloudflare Tunnel. Plano em `BRIEFING-CODEX-stack-operacao.md` | a criar (privado) |

> **Central Pixel Media:** o Twenty vai substituí-la, mas ela **não pode ser apagada nem desligada** sem ordem do fundador. A migração só copia os leads.

## Por que separado
- O repositório da agência (guias, kit de motion, modelos) ignora tudo o que está nesta pasta, menos este arquivo. Quem recebe o kit da agência **não** recebe o código nem os dados dos sistemas.
- Quem precisa de um sistema clona só ele, aqui dentro:
  ```powershell
  git clone <endereço-do-repositório> "software\<nome>"
  ```
- Cada sistema tem o seu acesso: dá para liberar o kit para um editor sem liberar o dashboard.

## Regras
- **Segredos nunca no Git:** `.env`, tokens, banco de dados (`instance/`) e logs ficam só na máquina. Cada sistema tem um `.env.example` com os nomes das variáveis, sem valores.
- **Ambiente Python (`.venv`) não se copia nem se move:** ele guarda caminhos da máquina. Recrie com `python -m venv .venv` e `pip install -r requirements.txt`.
- **Backup:** o código vai para o GitHub do próprio sistema. O banco de dados e o `.env` precisam de backup à parte (o dashboard tem `backup_db.py`).
