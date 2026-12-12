# Diano C. Budimbo Já — Portefólio

[![CI](https://github.com/dianobudimboja/Portfolio-Diano/actions/workflows/ci.yml/badge.svg)](https://github.com/dianobudimboja/Portfolio-Diano/actions/workflows/ci.yml)

**[dianobudimboja.vercel.app](https://dianobudimboja.vercel.app)** · [English](https://dianobudimboja.vercel.app/en/)

Portefólio pessoal de engenheiro de software, construído em Django como um
produto real: bilingue (PT/EN), conteúdo versionado como código, base de dados
PostgreSQL, formulário de contacto protegido contra abuso, testes
automatizados e CI.

## Stack

| Camada        | Tecnologia                                                        |
| ------------- | ----------------------------------------------------------------- |
| Backend       | Python 3.12, Django 5.2                                           |
| Base de dados | PostgreSQL (Neon) em produção, SQLite local e em previews          |
| Frontend      | Templates Django, CSS e JavaScript sem framework nem build          |
| Tipografia    | IBM Plex Sans variável, alojada no próprio site                    |
| Infra         | Vercel (função Python + ficheiros estáticos), WhiteNoise            |
| Qualidade     | Pytest, Ruff, GitHub Actions                                       |

## Arquitectura

```
content/portfolio.yaml ──sync_content──▶ PostgreSQL ──▶ Django views ──▶ HTML (PT | EN)
                                              ▲
                     formulário de contacto ──┘   (única escrita feita por visitantes)
```

**Conteúdo como código.** Projectos, experiência, competências e distinções
vivem em [`content/portfolio.yaml`](content/portfolio.yaml), com cada texto em
português e inglês. Em cada deploy de produção, `manage.py sync_content`
valida o ficheiro e espelha-o na base de dados. O histórico do Git é o
histórico do conteúdo, e o painel de gestão mostra o conteúdo apenas em
leitura para evitar duas fontes de verdade.

**Bilingue.** Português sem prefixo (`/`, `/projectos/lusona/`), inglês em
`/en/` com URLs traduzidos (`/en/projects/lusona/`). Os textos da interface
estão em `locale/en/LC_MESSAGES/django.po`.

**Previews isolados.** Os deploys de preview nunca escrevem na base de dados
de produção: arrancam uma base SQLite temporária a partir do YAML
(`api/index.py`). Só o deploy de produção aplica migrações e sincroniza
conteúdo (`build_files.sh`).

**Segurança.** Content-Security-Policy sem `unsafe-inline` (o único script
inline é permitido por hash), HSTS, cookies seguros, painel de gestão fora de
`/admin/`, e no formulário de contacto: honeypot, carimbo temporal assinado
contra submissões automáticas e limite de mensagens por IP.

**SEO.** Dados estruturados JSON-LD (Person, WebSite, CreativeWork,
BreadcrumbList), `hreflang`, sitemap bilingue, Open Graph por idioma e
[`/llms.txt`](https://dianobudimboja.vercel.app/llms.txt) para assistentes de IA.

## Desenvolvimento local

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env

python manage.py migrate
python manage.py sync_content
python manage.py createsuperuser      # painel em /gestao/
python manage.py runserver
```

## Tarefas comuns

| Tarefa                         | Comando                                                         |
| ------------------------------ | --------------------------------------------------------------- |
| Actualizar conteúdo            | editar `content/portfolio.yaml`, depois `python manage.py sync_content` |
| Validar conteúdo               | `python manage.py sync_content --check`                         |
| Actualizar traduções da UI     | `python scripts/i18n.py` e preencher o `.po`                    |
| Regenerar o CV (PT e EN)       | `python scripts/build_cv.py` (requer Playwright)                 |
| Testes e lint                  | `pytest && ruff check . && ruff format --check .`               |

O CV em PDF é gerado a partir do mesmo YAML do site, por isso nunca fica
desactualizado em relação ao portefólio.

## Deploy

Cada push para `main` publica em produção na Vercel. Variáveis de ambiente:

| Variável              | Obrigatória | Descrição                                            |
| --------------------- | ----------- | ---------------------------------------------------- |
| `DJANGO_SECRET_KEY`   | sim         | chave secreta do Django                              |
| `DATABASE_URL`        | sim         | ligação PostgreSQL (criada pela integração Neon)     |
| `SITE_URL`            | sim         | URL canónico, ex.: `https://dianobudimboja.vercel.app` |
| `DJANGO_DEBUG`        | não         | `False` por omissão                                  |
| `EMAIL_HOST`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DJANGO_EMAIL_BACKEND` | não | notificações por email das mensagens de contacto |

As mensagens de contacto ficam sempre guardadas na base de dados e visíveis em
`/gestao/`; o email é um extra opcional.

## Estrutura

```
api/index.py                 entrada WSGI da Vercel (+ arranque dos previews)
content/portfolio.yaml       todo o conteúdo do site, PT e EN
diano_portfolio/             settings e URLs do projecto
portfolio/
  content.py                 validação e sincronização do YAML
  models.py                  Project, Experience, SkillGroup, Recognition, ContactMessage
  views.py, forms.py         páginas e formulário de contacto
  middleware.py              CSP e Permissions-Policy
  templates/portfolio/       base, home, project, cv, llms.txt
locale/en/                   traduções da interface
static/portfolio/            CSS, JS, fontes, imagens, CVs
scripts/                     i18n.py, build_cv.py
tests/                       testes de conteúdo, páginas, SEO, segurança e contacto
```

## Licença

Código sob licença [MIT](LICENSE). Textos, fotografia e CV © Diano C. Budimbo Já.
