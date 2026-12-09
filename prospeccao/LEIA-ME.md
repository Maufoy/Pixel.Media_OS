# Prospecção ativa · Pixel Media

Todo dia o módulo busca empresas no Google Maps, confere o que cada uma tem (site, pixel, Instagram, anúncios ativos na Meta) e escreve o resumo, as oportunidades, a mensagem de abordagem e os dois follow-ups. Tudo vai para a aba **Prospecção** da [Central Pixel Media](https://claude.ai/artifact/3L9pUZc2irxy86bbgABEBh), onde ficam a fila do dia, o status de cada lead e o placar.

Desde 14/11/2026 a Central substitui a planilha **Prospecção · Pixel Media**. Para voltar à planilha, troque `"destino"` para `"planilha"` no `config.json`.

## Como funciona (versão 2, 13/11/2026)

**1. Coleta, feita pelo `prospectar.py`, sem IA:**
- **Google Maps:** as buscas do dia em rodízio (Local: Macapá e Santana; Nacional: uma cidade por dia). Guarda:
  - a **posição** de cada empresa na busca;
  - as **3 avaliações escritas**;
  - o perfil no Google: horário, descrição, fotos e categorias.
- **Filtro:** tira quem não tem telefone, as redes nacionais e quem já foi prospectado (`leads/historico.csv`).
- **Pesquisa das melhores** (`pesquisa.py`):
  - **site:** texto, Pixel da Meta, tag do Google Ads, Analytics, GTM e se funciona no celular;
  - **Instagram público:** seguidores, bio, 12 posts recentes, e legenda e curtidas dos 3 últimos (agent-browser, sem login);
  - **Biblioteca de Anúncios:** com o MCP `facebook-ads-library-mcp`, anúncios ativos com texto, data, destino e página. Separa em **confirmados** (a página ou o destino batem com a empresa), **prováveis** (mesmo nome) e **descartados** (outra cidade, outra UF ou outro DDD).
  - **Receita Federal** (`cnpj.py`, grátis): procura o CNPJ nesta ordem:
    1. no site, incluindo as páginas de contato, sobre e privacidade;
    2. no registro do domínio .br (registro.br);
    3. pelo nome (Casa dos Dados).

    Depois puxa os dados da BrasilAPI e confere pelo telefone, CEP ou endereço do Maps. Na planilha entram as colunas **CNPJ**, **Dono**, **Empresa na Receita** (porte, anos e atividade), **Telefone comercial** (Maps e site) e **Telefone CNPJ** (o da Receita, que às vezes é do contador). Quando a conferência fica incompleta, aparece "(a confirmar)".
  - **Instagram que falta:** quando o Instagram não está no site nem no Maps, o módulo procura na web (DuckDuckGo) pelo nome, e também pelo nome fantasia da Receita. Só aceita o perfil se o telefone do Maps estiver na bio, ou se o nome bater e a cidade aparecer no perfil. Na planilha ele aparece com "(achado na web)".
  - **Anúncios que pararam:** essa busca está desligada. No Brasil, a Biblioteca da Meta só mostra anúncios inativos quando são políticos ou sociais, então para comércio a resposta é sempre "nenhum". O código continua lá (passo `parados`) caso a Meta mude isso.
  - **Google Ads:** quantos anúncios do Google levam para o site, segundo a Central de Transparência de Anúncios. Conta anúncios de qualquer data.
  - **Site no celular:** tempo de carregamento e peso, medidos numa tela de celular. Se você puser uma chave da API do PageSpeed em `config.json` (`"pagespeed_key"`), a medição passa a usar a nota oficial do Google.
- **Mesmo dono:** empresas com a mesma raiz de CNPJ (os 8 primeiros dígitos) ficam marcadas. A de menor prioridade perde 30 pontos e recebe a observação "mesmo dono de X". O registro fica em `leads/grupos.csv`.
- **Prioridade:** parte da análise e é ajustada pelos dados novos. Cada ajuste aparece na coluna **Motivos da prioridade**:
  - **sobem:** anos de empresa, porte maior, Google Ads, Instagram ativo e site lento;
  - **descem:** MEI ou empresa com menos de 1 ano, nas ofertas de tráfego, e o mesmo dono.
- **Cobertura:** cada lote ganha uma linha em `leads/cobertura.csv` com a porcentagem de Instagram, CNPJ, anúncios, sites medidos e "sem gancho". Assim dá para ver se cada melhoria funcionou.
- Salva o lote em `leads/AAAA-MM-DD.csv` e as **fichas** em `leads/fichas/AAAA-MM-DD.json`.

**2. Escrita, feita pelo Claude, na rotina das 7h30:** ele lê as fichas e segue o [GUIA-DE-ESCRITA.md](GUIA-DE-ESCRITA.md), que junta as skills prospecting, cold-email e copywriting. Para cada lead escreve:
- resumo;
- gancho com fontes;
- oportunidades e oferta;
- uma mensagem única, baseada em fatos da ficha.

Quando não há fato específico, marca "sem gancho" em vez de inventar.

**3. Central:** `py prospectar.py --aplicar leads/fichas/AAAA-MM-DD-escrita.json` junta a escrita no lote. Depois grava um arquivo por lead em `leads/central/AAAA-MM-DD/`, com o índice em `_indice.json`. O Claude leva esses arquivos para a coleção `prospeccao` da Central com a ferramenta ArtifactData:
- `batch` de até 50 por vez, com `file_path`;
- `set` para lead novo e `update` (com a versão) para quem já está lá.

Os arquivos só têm pesquisa e escrita. Status, datas, observações e histórico são da conversa: só mudam na Central e a importação nunca mexe neles.

## Rotina

- Rodada completa: a tarefa agendada faz tudo de segunda a sábado, às 7h30.
- Só a coleta: `py prospectar.py --sem-planilha`, de 15 a 25 minutos.
- Pesquisar um lote que já existe: `py prospectar.py --pesquisar leads/AAAA-MM-DD.csv`.
- Só CNPJ e telefones de um lote já pesquisado: `py prospectar.py --cnpj leads/fichas/AAAA-MM-DD.json`. Atualiza a planilha e mantém Status e Observações.
- Completar um lote antigo com tudo o que é novo (CNPJ, Instagram que faltava, Google Ads, site e prioridade): `py prospectar.py --enriquecer leads/fichas/AAAA-MM-DD.json`. Leva de 10 a 15 minutos.
- Ver a cobertura de um lote: `py prospectar.py --cobertura leads/fichas/AAAA-MM-DD.json`.
- Uma frente só: `py prospectar.py --so Local`.
- Lote maior ou cidade escolhida, só nesta rodada: `py prospectar.py --so Local --volume 50 --buscas 7 --cidade-local "Macapá, AP"`, e para o Nacional, `--cidade-nacional "Manaus, AM"`. As buscas seguem o rodízio. Mais buscas significa mais tempo e mais risco de bloqueio do Maps, então use com moderação.
- Sem mandar para a planilha: `--sem-planilha`.
- Mudou os modelos de mensagem? `py prospectar.py --refazer leads/AAAA-MM-DD.csv` reescreve análise e mensagens do lote e atualiza a planilha, sem mexer em Status e Observações. Para mandar um lote depois: `py prospectar.py --reenviar leads/AAAA-MM-DD.csv`.
- **O envio é você quem faz.** Comece com 15 a 30 envios por dia. Disparo automático no WhatsApp para quem nunca falou com você derruba o número.

## Depois do envio (Central, aba Prospecção)

Na Central, a aba **Prospecção** abre na **Fila do dia**, que reúne o que fazer hoje nesta ordem:

| Ação | Quando aparece | O que fazer |
|---|---|---|
| **Responder hoje** | Status "Respondeu" | Responder ainda hoje. Se pediram o material, rode `py prospectar.py --entregar "<nome>"` e peça ao Claude para completar o kit |
| **Follow-up 1** | 3 dias depois de "Mensagem enviada" | Abrir a conversa (o texto já vai junto), enviar e mudar para "Follow-up 1 enviado" |
| **Follow-up 2** | 4 dias depois do 1º | O mesmo, depois mudar para "Follow-up 2 enviado". É a despedida |
| **Retomar** | Na data de "Próximo contato" de quem está em conversa, com proposta, com reunião ou disse "Não agora" | Retomar com uma ideia nova |
| **Encerrar** | 7 dias depois do 2º follow-up, sem resposta | Marcar "Sem resposta" e não chamar mais |
| **Enviar** | Os 20 "Novo" de maior prioridade | Revisar, enviar e mudar para "Mensagem enviada" |

- **Cada item tem os botões do passo.** "Abrir com a mensagem" abre o WhatsApp com o texto. "Enviei", "Enviei o follow-up" e "Marcar sem resposta" mudam o status, e "Respondeu" aparece nos follow-ups. "Abrir" mostra o lead inteiro: status, próximo contato, observações, a pesquisa, a mensagem, os follow-ups e o histórico.
- **Datas:** quando o status muda, a Central preenche a data de envio e o próximo contato e guarda o histórico.
- **Prazos:** "Em conversa" volta em 2 dias, "Proposta enviada" em 3, "Não agora" em 30. Em "Reunião marcada", escreva a data da reunião em "Próximo contato". Data que cai no domingo passa para segunda.
- **Funil de vendas:** quando a conversa andar, o botão **Levar para o funil de vendas** cria o lead na aba Leads da Central, na etapa certa e com o resumo nas observações. Daí em diante ele segue até Clientes. Ele sai da fila de prospecção e fica marcado "no funil de vendas".
- **Placar:** enviadas, respostas, taxa de resposta, reuniões, propostas e fechamentos, por frente, por nicho, por nota (para ver se a prioridade acerta), com e sem gancho, e semana a semana.
- **Painel:** os envios da prospecção contam nas abordagens do dia e no funil, e o quadro "Para hoje" mostra o resumo da fila.
- Os follow-ups do dia 3 e do dia 7 vêm prontos da escrita (Passo 4 do guia). Quando falta, entra um texto padrão.
- **Telefone fixo:** quando o número do Maps é fixo, a Central usa o primeiro celular que aparece em "Telefone comercial", vindo do site. Se não houver nenhum, o item mostra o Instagram.
- **Kit de entrega:** `py prospectar.py --entregar "Suelem"` cria `leads/entregas/AAAA-MM-DD-<empresa>.md` com o que foi prometido, os fatos com fonte, os links para gravar a tela, o pacote e as objeções. O Claude completa com a ideia (ou o roteiro do vídeo), a resposta, o preço e as objeções do lead.

## Ajustes

Em `config.json` dá para mudar:
- o volume por frente (`por_dia`);
- os nichos e as buscas;
- as cidades nacionais;
- as redes a excluir;
- o seu nome na mensagem (`remetente`).

O rodízio fica salvo em `estado.json`: apague o arquivo para recomeçar do zero.

## Arquivos

| Arquivo | O que é |
|---|---|
| `prospectar.py` | O pipeline completo |
| `config.json` | Nichos, cidades, volume e redes a excluir |
| `apps-script.gs` | O conector da planilha (fica preso à planilha, implantado como App da Web) |
| `.planilha` | URL do App da Web (linha 1) e token (linha 2). Não compartilhe |
| `leads/AAAA-MM-DD.csv` | O lote de cada dia |
| `leads/historico.csv` | Todo mundo que já foi prospectado (evita repetir) |
| `leads/brutos/` | O que veio do Maps, antes do filtro |
| `google-maps-scraper-kit/` | O scraper (github.com/Mahanaicoach/google-maps-scraper-kit, MIT) |
| `pesquisa.py` | Pesquisa por lead: site, Instagram, anúncios e perfil no Google |
| `cnpj.py` | CNPJ, dono e telefones da Receita, com conferência. Teste: `py cnpj.py "Nome" "Cidade, UF" "telefone" "endereço" "site"` |
| `leads/grupos.csv` | Raiz de CNPJ de quem já foi abordado (marca "mesmo dono") |
| `leads/cobertura.csv` | Quanto de cada dado cada lote conseguiu |
| `leads/cnpj-cache.json` | Cache das consultas (CNPJ 30 dias, domínio 90 dias) |
| `leads/entregas/` | Kits de resposta de quem respondeu (`--entregar`) |
| `leads/central/AAAA-MM-DD/` | Um JSON por lead para importar na Central (coleção `prospeccao`) |
| `GUIA-DE-ESCRITA.md` | Como o Claude escreve resumo, gancho e mensagem |
| `leads/fichas/` | Fichas de pesquisa e escrita de cada dia |
| `ferramentas/facebook-ads-library-mcp/` | MCP da Biblioteca de Anúncios (venv em `~/.pixel-media/venv-fbads`), registrado em `.mcp.json` |
| `ferramentas/anuncios_fb.py` | Usa o MCP em lote e lê a Biblioteca em português |

## Cuidados

- Tirar dados do Google Maps vai contra os termos do Google. No volume do módulo (2 buscas por frente por dia), o risco é baixo. Se aparecer "unusual-traffic", espere algumas horas.
- Telefones e e-mails são dados pessoais (LGPD). Use só para a abordagem comercial e, se a pessoa pedir, tire o contato da lista. Marque "Sem interesse" na planilha e não chame de novo.
- A Biblioteca de Anúncios mostra o anunciante pelo nome da página. Se a página tiver outro nome, a busca pode dar "nenhum ativo" sem ser verdade. Antes de citar isso numa conversa, confira.
