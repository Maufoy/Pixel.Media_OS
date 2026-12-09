# Pasta de cliente · modelo

Cada cliente da Pixel tem uma pasta `clientes/<slug>/` (slug curto, sem acento: `juliana-fisio`, `bella-studio`). Para começar um cliente novo, copie esta pasta inteira e preencha `00-ficha.md` e `marca/guia.md` **antes** de produzir qualquer peça.

```powershell
Copy-Item -Recurse "clientes\_modelo" "clientes\<slug>"
```

## O que vai em cada pasta

| Pasta | O que tem | Como nasce cada peça |
|---|---|---|
| `00-ficha.md` | Quem é, o que vende, plano contratado, contatos de trabalho, combinados | Preenchida no início, atualizada a cada mudança de plano |
| `CLAUDE.md` | As regras para o Claude nesta pasta (usar a marca **do cliente**) | Já vem pronto; ajuste o nome |
| `marca/` | `guia.md` (voz, cores, fontes, regras), `logo/`, `fontes/`, `fotos/` (fotos reais e autorizadas), `motion-brand/` (a marca no formato da motion-director) | Na entrada do cliente |
| `estrategia/` | `01-diagnostico.md`, `02-oferta.md`, `03-plano.md` (canais, verba, calendário) | Diagnóstico antes do primeiro anúncio |
| `anuncios/` | Uma pasta por campanha: `AAAA-MM-DD-<campanha>/` com `copy.md`, `criativos/`, `publicos.md`, `resultado.md` | Copy com as skills `ad-creative` e `copywriting`; o resultado entra no fim |
| `conteudo/` | Uma pasta por post: `AAAA-MM-DD-<slug>/`, com os arquivos do time de conteúdo (`01-pauta.md` a `05-edicao.md`) | Skill `time-de-conteudo`, apontando para esta pasta |
| `videos/` | Uma pasta por vídeo: `AAAA-MM-DD-<slug>/`, copiada de um modelo de `marca/motion/` | Kit de motion da Pixel com a marca do cliente |
| `design/` | Estáticos, páginas, propostas e decks em HTML para o cliente | Skills `impeccable` e `design-taste-frontend` |
| `relatorios/` | `AAAA-MM.md`: investimento, contatos, vendas, o que muda no mês seguinte | Todo mês |
| `privado/` | Contrato, notas fiscais, dados pessoais. **Fora do Git.** Nunca senha nem token | Quando houver |

## Regras
- **A marca da peça é a do cliente.** O guia da Pixel (`marca/guia-da-marca.md`) só entra nos processos: como trabalhamos, número real, escassez verdadeira, uma fase por vez com aprovação.
- **O que é da Pixel e serve para todos** (kit de motion, modelos, aprendizados) fica em `marca/`. Um aprendizado com um cliente que vale para todos sobe para lá (`marca/motion/APRENDIZADOS.md`).
- **Material do cliente só com autorização.** Rosto, fachada e produto do cliente nunca são gerados por IA como se fossem reais.
- Senha e acesso a contas: no gerenciador de senhas, nunca em arquivo.
