# job-hunt-ai

Transforma um agente de IA de código (Kiro, Claude Code, Codex, Cursor, Gemini CLI...) num assistente de busca de emprego cuidadoso e honesto. Ele encontra vagas, filtra pelas suas regras, adapta o currículo a cada vaga, prepara a candidatura, mantém um tracker e um painel, e devolve para você tudo o que exige uma pessoa: login, vídeo, consentimento, mensagem e envio final.

Baseado no projeto [job-hunt-agent](https://github.com/lincolixavier/job-hunt-agent) (MIT), com estas adições:

- **Descoberta por competências** (`jobhunt discover`): busca na Gupy, em quadros Greenhouse/Lever/Ashby de empresas, em portfólios de VC (Getro) e no Aworkado, ranqueia por aderência e roda de forma incremental, sem reprocessar vagas já vistas.
- **Execução diária** (`bin/jobhunt-daily`), pronta para cron.
- **Painel** (`jobhunt panel`): `me/panel.html` com o que precisa de você, entrevistas, aguardando retorno, descartes com motivo e descobertas ainda não qualificadas.
- **Fetch de Gupy e InHire**, além de Ashby, Lever e Greenhouse.
- **Navegador visível persistente** via Playwright MCP, com login sempre manual e LinkedIn bloqueado para automação.
- **Memória de conhecimento** (`me/knowledge/`): fatos confirmados, respostas aprovadas por empresa, correções e lições, cada uma com origem e escopo de reuso.
- **Política de autonomia** (`workflows/autonomy.md`): o que o agente pode fazer sozinho e o que sempre volta para você.

Nenhum dado pessoal está neste repositório. Tudo o que é seu fica em `me/`, que é ignorado pelo git.

---

## Requisitos

- Python 3.11 ou superior (a CLI usa só a biblioteca padrão).
- Um agente de IA que leia `AGENTS.md` (veja [docs/agents.md](docs/agents.md)).
- Opcional, para preencher formulários e ler e-mail: Node.js 18+ (para `npx`) e Google Chrome.
- Opcional, para gerar PDF do currículo: Chrome/Chromium instalado (o `jobhunt doctor` confere).

## Instalação

```bash
git clone https://github.com/effelima/job-hunt-ai.git
cd job-hunt-ai
make setup                  # cria .venv e instala a CLI jobhunt
source .venv/bin/activate   # ou use bin/jobhunt sem instalar
jobhunt init                # cria seu espaço privado em me/
jobhunt doctor              # confere Python, navegador e configuração
```

## Primeiro uso: configurar seu perfil

1. Copie seus currículos originais (PDF, DOCX) para `me/base/`. O agente lê, mas nunca edita esses arquivos.
2. Abra seu agente na pasta do repositório e peça: **"set me up"** (ou `/setup` no Claude Code). Ele segue [workflows/setup.md](workflows/setup.md):
   - transforma seu currículo em dados em `me/cv.toml` (cada fato uma vez só);
   - pergunta suas regras em `me/profile.toml`: modalidade, cidade, tipo de contrato, pretensão, palavras que eliminam uma vaga, frases proibidas na escrita;
   - gera um primeiro CV para você aprovar.
3. Revise `me/profile.toml` e `me/cv.toml`. Tudo o que o agente escrever em candidaturas sai daí ou do que você disser na conversa. Se um fato não estiver lá, ele pergunta em vez de inventar.

## Uso no dia a dia

Peça em linguagem natural. O agente escolhe o workflow em [`workflows/`](workflows/):

| Você diz | O que acontece |
|---|---|
| "procure vagas", "nova rodada" | [hunt](workflows/hunt.md): descobre, filtra, pontua e registra no tracker |
| "candidate-se a esta vaga" + link | [apply](workflows/apply.md): checa duplicidade, adapta o CV, preenche o formulário |
| "veja meu e-mail", "alguma novidade?" | [inbox](workflows/inbox.md): lê respostas, atualiza o tracker |
| "me prepare para a entrevista" | [prep](workflows/prep.md): material com vaga, histórias e perguntas |
| "faça o follow-up" | [follow-up](workflows/follow-up.md) |
| "rotina diária" | [daily](workflows/daily.md) |
| "retrospectiva" | [learn](workflows/learn.md): consolida correções e lições |

Comandos úteis da CLI (referência completa em [docs/cli.md](docs/cli.md)):

```bash
jobhunt discover --incremental            # vagas novas por famílias de termos
jobhunt fetch <url> --save me/postings/x.md   # salva o texto da vaga
jobhunt screen <url|arquivo>              # 0 passa, 3 revisar, 4 rejeitar
jobhunt track find "<empresa>"            # nunca se candidatar duas vezes
jobhunt cv new <slug> --base <angulo>     # cria o arquivo de adaptação
jobhunt cv build <slug>                   # gera o PDF em me/cvs/ (falha se passar do limite de páginas)
jobhunt ask --posted "12000-18000" --period month   # pretensão a digitar, pela sua política
jobhunt lint rascunho.txt --kind form_answer          # frases proibidas, travessão, limite de caracteres
jobhunt track add|set ...                 # registra cada vaga e cada mudança de etapa
jobhunt status && jobhunt panel           # atualiza me/STATUS.md e me/panel.html
```

Abra `me/panel.html` no navegador para ver o que precisa de você.

## Descoberta diária automática (opcional)

Configure fontes e termos na seção `[discovery]` de `me/profile.toml` (fontes: `gupy`, `boards`, `getro:<id>`, `aworkado`; detalhes em [docs/sources.md](docs/sources.md)). Para rodar todo dia às 7h30:

```bash
crontab -e
# adicione a linha, trocando o caminho:
30 7 * * * /caminho/para/job-hunt-ai/bin/jobhunt-daily
```

O script só lê fontes públicas, nunca se candidata nem envia mensagem. O log fica em `me/discover/cron.log` e o resultado em `me/discover/latest.json`.

## Navegador para formulários e e-mail (opcional)

1. Copie o exemplo e ajuste `userDataDir` para um caminho absoluto de uma pasta só desse navegador:
   ```bash
   mkdir -p me/browser
   cp docs/examples/playwright.example.json me/browser/playwright.json
   ```
2. Inicie o navegador visível: `make browser` (Playwright MCP em `http://127.0.0.1:8931/mcp`).
3. Conecte seu agente a esse MCP (exemplo para Codex em `.codex/config.toml`).
4. Faça você mesmo o login no Gmail e nos portais nessa janela. O agente reutiliza a sessão, mas nunca digita senha, código ou resolve CAPTCHA.

Detalhes e regras: [docs/browser-onboarding.md](docs/browser-onboarding.md). Peculiaridades de cada portal: [docs/portals.md](docs/portals.md).

## O que o agente nunca faz sozinho

- Inventar experiência, número, ferramenta, cargo ou diploma.
- Enviar e-mail ou mensagem sem você aprovar destinatário, assunto e texto.
- Digitar senha, CPF, documento, dados bancários, endereço completo; resolver CAPTCHA; aceitar oferta.
- Automatizar o LinkedIn (descoberta só por fontes externas; ações lá são manuais).
- Aceitar um consentimento novo, começar teste, gravar vídeo ou responder história pessoal que não esteja na sua base.
- Candidatar-se duas vezes à mesma empresa sem sua exceção explícita.

O que ele pode enviar sem perguntar de novo é definido por você em `workflows/autonomy.md` e `me/profile.toml`. Se preferir aprovar cada envio, diga isso no início: "não envie nenhuma candidatura sem minha aprovação".

## Onde ficam as coisas

```text
AGENTS.md            instruções que todo agente lê (CLAUDE.md importa)
workflows/           playbooks: setup, hunt, apply, inbox, prep, follow-up, daily, learn, autonomy
src/jobhunt/         CLI jobhunt (Python, sem dependências)
bin/                 bin/jobhunt (sem instalar) e bin/jobhunt-daily (cron)
docs/                guias, fontes de vagas, portais, escrita, exemplos
me/                  SEUS dados (criado por jobhunt init, nunca versionado)
  profile.toml         regras, contato, pretensão, escrita, descoberta
  cv.toml              currículo como dados
  base/                currículos originais
  targets/ cvs/        adaptações por vaga e PDFs gerados
  postings/            texto salvo das vagas
  tracker.csv          fonte da verdade de cada vaga
  knowledge/           memória: fatos, respostas aprovadas, lições
  log/ drafts/ prep/   relatórios, rascunhos e preparação de entrevistas
```

## Privacidade

`me/` está no `.gitignore` e fica só na sua máquina. Antes de abrir um PR ou publicar um fork, rode `git status` e confirme que nada de `me/`, currículos, prints ou exportações entrou. A CLI só faz requisições de rede em `fetch` e `discover`, para APIs públicas de vagas. O que o seu agente envia ao provedor de modelo depende da configuração desse provedor.

## Desenvolvimento

```bash
make check    # ruff + pytest, o mesmo que o CI roda
```

Mantenha a CLI sem dependências externas e acrescente testes em `tests/`. Veja [CONTRIBUTING.md](CONTRIBUTING.md) e [docs/responsible-use.md](docs/responsible-use.md).

## Licença

[MIT](LICENSE). Projeto original: [lincolixavier/job-hunt-agent](https://github.com/lincolixavier/job-hunt-agent).
