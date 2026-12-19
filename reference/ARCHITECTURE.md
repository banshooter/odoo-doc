---
title: "Odoo 20.0 - Architecture Overview"
---

# Odoo 20.0 - Architecture Overview

> Audience: developers who are new to this repository.
> Scope: the Odoo Community server at branch `20.0` (`odoo/release.py` ->
> `version_info = (20, 0, 0, FINAL, 0, '')`, i.e. a **released, stable**
> version). Python 3.12 - 3.14, PostgreSQL as the only database.

## 1. The big picture

Odoo is a single Python application server that serves a web client, a
website, and RPC APIs on top of one PostgreSQL database per tenant. Almost
everything a user sees (Sales, Accounting, Inventory, Website, ...) is an
**addon** (module) plugged into a small **framework** core.

```
               Browser (web client / website / portal / POS)
                 |   HTTP, JSON-RPC, JSON-2, websocket (bus)
                 v
   +-----------------------------------------------------------+
   |  odoo-bin  ->  odoo.cli  ->  odoo.service.server           |
   |   Threaded | Prefork (workers) | Gevent (long polling)    |
   +-----------------------------------------------------------+
   |  odoo.http  (WSGI app: router, dispatchers, sessions)      |
   +-----------------------------------------------------------+
   |  Registry (one per database)  <-  odoo.modules (loader)    |
   |  ORM: odoo.orm / odoo.models / odoo.fields / odoo.api      |
   |  Environment (cr, uid, context) + cache + transaction      |
   +-----------------------------------------------------------+
   |  Addons: base, web, mail, bus, account, sale, stock, ...   |
   |  (Python models + XML views/data + JS/Owl/SCSS assets)     |
   +-----------------------------------------------------------+
   |  odoo.sql_db (psycopg2 connection pool)                    |
   +-----------------------------------------------------------+
                 |
                 v
           PostgreSQL  (+ filestore on disk for attachments)
```

## 2. Repository layout

| Path | What it is |
| --- | --- |
| `odoo-bin` | Entry point script. Runs `odoo.cli.main()`. |
| `odoo/` | The framework package (importable as `odoo`). |
| `odoo/addons/` | Framework-level addons, mainly `base` plus framework test modules (`test_*`). |
| `addons/` | ~650 business and technical addons (`web`, `mail`, `account`, `sale`, `stock`, `website`, `l10n_*`, ...). |
| `setup/` | Packaging: Debian/RPM/Windows builders, Docker build files, WSGI example, sandboxing (`bwrap`, `firejail`). |
| `debian/` | Debian packaging: default `odoo.conf`, systemd unit `odoo.service`, `postinst`, ... |
| `skills/` | Machine- and human-readable house rules (coding guidelines, git, stable policy, security, review). Read these! |
| `requirements.txt` | Pinned Python dependencies (aligned with Ubuntu 24.04 / Debian 12-13 packages). |
| `ruff.toml` | Linter configuration used by the CI (runbot). |
| `setup.py`, `setup.cfg`, `MANIFEST.in` | Python packaging metadata. |

### 2.1 Inside `odoo/` (the framework)

| Package | Responsibility |
| --- | --- |
| `odoo/cli/` | Sub-commands of `odoo-bin`: `server` (default), `shell`, `scaffold`, `db`, `module`, `start`, `i18n`, `neutralize`, `obfuscate`, `deploy`, `cloc`, `upgrade_code`, `help`. Each is a `Command` subclass. |
| `odoo/service/` | Process model: `ThreadedServer`, `PreforkServer` (+ `WorkerHTTP`, `WorkerCron`), `GeventServer`; file watchers for `--dev=reload`; RPC services (`common`, `model`). |
| `odoo/http/` | Werkzeug-based WSGI application (`router.Application`, exposed as `odoo.http.root`), `Request`, `Response`, `Stream`, sessions, routing map, and the dispatchers `HttpDispatcher`, `JsonRPCDispatcher`, `Json2Dispatcher`. |
| `odoo/orm/` | The ORM implementation: `models.py` (`BaseModel`, `Model`, `AbstractModel`, `TransientModel`), all field types (`fields_*.py`), `environments.py` (`Environment`, `Transaction`, `Cache`), `registry.py`, `domains.py`, `query.py`, `decorators.py` (`@api.*`), `commands.py` (x2many `Command`). |
| `odoo/models`, `odoo/fields`, `odoo/api` | Thin public facades re-exporting from `odoo.orm`. Import from these in addon code. |
| `odoo/modules/` | Module discovery, manifest parsing, dependency graph (`module_graph.py`), install/update loading (`loading.py`), migrations (`migration.py`), database creation (`db.py`), neutralization. |
| `odoo/sql_db.py` | psycopg2 connection pool and `Cursor` wrapper. |
| `odoo/tools/` | Utilities: config parser (`config.py`), XML/CSV data import (`convert.py`), translations, `safe_eval`, image/PDF helpers, SQL helpers, profiler, misc. |
| `odoo/tests/` | Test framework: `TransactionCase`, `HttpCase`, tags, test runner, browser (Chrome) driver for tours. |
| `odoo/upgrade/`, `odoo/upgrade_code/` | Hooks for database upgrade scripts and automatic source-code upgrade scripts. |
| `odoo/exceptions.py` | `UserError`, `ValidationError`, `AccessError`, `MissingError`, ... |

## 3. Process model (how the server runs)

`odoo-bin` -> `odoo.cli.command.main()` -> `odoo.cli.server.Server.run()` ->
`odoo.service.server.start()` picks one of three servers:

| Mode | When | Notes |
| --- | --- | --- |
| **ThreadedServer** | `--workers=0` (default) | One process, one thread per HTTP request, plus cron threads (`--max-cron-threads`, default 2). Ideal for development. Supports `--dev=reload`. |
| **PreforkServer** | `--workers=N` (N > 0, Unix only) | A master process forks N `WorkerHTTP` processes and `--max-cron-threads` `WorkerCron` processes. Workers are recycled on memory/time limits (`--limit-memory-soft/hard`, `--limit-time-cpu/real`, `--limit-request`). Production mode. |
| **GeventServer** | Spawned automatically by the prefork master on `--gevent-port` (default 8072) | Handles long-lived connections: the `bus` websocket (`/websocket`) used for live notifications, chat, etc. |

The main HTTP port is `--http-port` (default **8069**). In production a
reverse proxy (nginx, ...) routes `/websocket` to 8072 and everything else to
8069 (see the deployment guide).

Background jobs are `ir.cron` records executed by cron threads/workers; they
coordinate across processes using PostgreSQL locks and `LISTEN/NOTIFY`.

## 4. Request lifecycle

1. The WSGI server (Odoo's own, or gunicorn/uwsgi via
   `setup/odoo-wsgi.example.py`) calls `odoo.http.root` (`Application.__call__`).
2. Static files (`/<module>/static/...`) are served directly.
3. A `Request` is built; the session is loaded from the session store
   (filesystem, in the data dir).
4. The database is selected (session, `?db=`, `--db-filter`, or the only
   available one). Its **Registry** is fetched (loaded on first use).
5. The URL is matched against the routing map built from all
   `@http.route` methods of the installed modules' controllers.
6. `ir.http` (a model, so modules can extend it) performs authentication
   (`auth='user' | 'public' | 'none' | 'bearer'`), then the matched
   **dispatcher** runs the endpoint:
   - `type='http'` -> `HttpDispatcher` (HTML pages, file downloads, forms; CSRF checked)
   - `type='jsonrpc'` -> `JsonRPCDispatcher` (used by the web client: `/web/dataset/call_kw/...`)
   - `type='json2'` -> `Json2Dispatcher` (`/json/2/<model>/<method>`, bearer API-key auth: the modern external API, provided by the `rpc` addon)
7. The endpoint runs inside a database transaction; on success it commits,
   on exception it rolls back. Serialization failures (concurrent updates)
   are retried automatically (`odoo/http/retrying.py`).
8. Post-commit hooks (`cr.postcommit`) run, the response is sent.

## 5. Registry, environment and ORM

- **Registry** (`odoo/orm/registry.py`): one per database, maps model names
  (`'res.partner'`) to Python classes built from all installed modules.
  Rebuilt when modules are installed/updated; other workers detect the
  change through sequence counters in the database and reload.
- **Model classes are composed dynamically.** Every module can
  `_inherit = 'res.partner'` to add fields or override methods. At load time
  the registry builds the final class by stacking all these definitions in
  dependency order, so `super()` walks through every module's override.
  - `_inherit` (same `_name`): extend in place.
  - `_inherit` + new `_name`: copy (prototype inheritance).
  - `_inherits = {'res.partner': 'partner_id'}`: delegation (composition).
- **Environment** (`self.env`): bundles the cursor (`env.cr`), the user
  (`env.uid` / `env.user`), the `context`, and the company. Recordsets carry
  their environment; `with_user()`, `with_company()`, `with_context()`,
  `sudo()` return new recordsets in a modified environment.
- **Recordsets**: every model operation works on ordered sets of records
  (`self` may hold 0..N records). Field values are fetched lazily and
  batched via the per-transaction **cache**; writes are buffered and
  **flushed** to SQL before queries that depend on them.
- **Computed fields** (`compute=`, `@api.depends`) are recomputed
  automatically when dependencies change; `store=True` persists them.
- **Constraints**: `@api.constrains` (Python) and model-level SQL
  constraints/indexes declared as class attributes (`models.Constraint`,
  `models.Index`).
- **Domains** (`[('state', '=', 'sale')]` or `odoo.orm.domains.Domain`)
  express filters and are translated to SQL by `odoo/orm/query.py`.

### 5.1 Security model

- **Users and groups**: `res.users`, `res.groups`.
- **Access rights (new in this version)**: the old `ir.model.access` (ACLs)
  and `ir.rule` (record rules) are unified into a single **`ir.access`**
  model, declared in `security/ir.access.csv` with columns
  `id,name,model_id,group_id/id,operation,domain`.
  - Rows with a group grant permissions (OR-ed); rows without a group are
    global restrictions (AND-ed). No row = no access (default deny).
- `sudo()` bypasses access checks - use it deliberately and narrowly.
- Field-level: `groups=` attribute on fields and view elements.

## 6. Modules (addons)

A module is a directory with a `__manifest__.py` and an `__init__.py`:

```
my_module/
  __init__.py            # imports models, controllers, wizard, ...
  __manifest__.py        # name, version, depends, data, demo, assets, license
  models/                # one model per file: sale_order.py, res_partner.py
  views/                 # *_views.xml, *_templates.xml, *_menus.xml
  security/              # ir.access.csv, <module>_security.xml (groups)
  data/                  # *_data.xml (loaded always), *_demo.xml (demo only)
  controllers/           # HTTP routes
  wizard/                # TransientModel dialogs
  report/                # QWeb PDF reports, SQL-view reports
  static/src/            # JS (Owl), XML templates, SCSS
  static/tests/          # JS tests (Hoot) and tours
  tests/                 # Python tests (test_*.py, imported in tests/__init__.py)
  i18n/                  # .pot / .po translations
  populate/              # data generators for performance testing
```

### 6.1 Loading

`odoo/modules/loading.py`:

1. Discover modules from `--addons-path`.
2. Build the dependency graph from `depends` (`module_graph.py`).
3. Load `base` first, then modules in topological order: import Python
   code, register model classes, set up the database schema
   (tables/columns/constraints), then load the XML/CSV files listed in
   `data` (and `demo` if demo data is enabled).
4. Run migration scripts (`migrations/<version>/pre-*.py`, `post-*.py`,
   `end-*.py`) when updating with `-u`.
5. Install `auto_install` modules whose dependencies are all installed
   (this is how **bridge modules** like `sale_stock` appear).

Module state lives in the `ir.module.module` table. `-i mod` installs,
`-u mod` updates (re-reads XML data and upgrades schema).

### 6.2 Key foundation modules

| Module | Role |
| --- | --- |
| `base` (`odoo/addons/base`) | The kernel data model: `ir.model`, `ir.ui.view`, `ir.actions.*`, `ir.cron`, `ir.attachment`, `ir.http`, `ir.qweb`, `ir.access`, `res.users`, `res.partner`, `res.company`, `res.currency`, ... |
| `web` | The web client (Owl framework, views, assets bundles), core JS services, JS test framework (Hoot). |
| `bus` | Real-time notifications over websocket (served by the gevent worker). |
| `mail` | Chatter, messaging, followers, activities, email gateway. Most business models inherit `mail.thread`. |
| `portal`, `website` | Customer-facing portal and CMS / website builder. |
| `account`, `sale`, `purchase`, `stock`, `mrp`, `hr`, `project`, `point_of_sale`, `crm` | Business apps. |
| `l10n_*` | Country localizations (charts of accounts, taxes, e-invoicing). |
| `<app>_<app>` (e.g. `sale_stock`, `project_purchase`) | Bridge modules, `auto_install` when both apps are present. |

## 7. Views, data and the UI

- **XML data files** create records (`<record model="ir.ui.view" id="...">`)
  identified by **XML ids** (`module.record_id`, stored in
  `ir.model.data`). This is how views, menus, actions, groups,
  sequences, crons, email templates, etc. are shipped.
- **Views** (`ir.ui.view`): `list`, `form`, `kanban`, `search`, `calendar`,
  `pivot`, `graph`, ... Views inherit each other with XPath
  (`inherit_id` + `<xpath expr="//field[@name='partner_id']" position="after">`).
- **QWeb** is the XML template engine used both server-side
  (`ir.qweb`: website pages, PDF reports, emails) and client-side (Owl
  templates).
- **Actions** (`ir.actions.act_window`, `ir.actions.server`, ...) and
  **menus** (`ir.ui.menu`) wire the UI together.
- **PDF reports** are QWeb templates rendered to HTML, converted to PDF with
  wkhtmltopdf.

## 8. Web client (frontend)

- Lives in `addons/web/static/src/`: `core/` (services, registries,
  components), `views/`, `fields/`, `model/`, `webclient/`, `public/`
  (website/portal "interactions").
- Built on **Owl** (Odoo's component framework, vendored in
  `addons/web/static/lib/owl`). Vendored libraries live in `static/lib/`.
- Native ES modules (imports use the `@<module>/...` alias, e.g.
  `import { registry } from "@web/core/registry"`), transpiled and bundled server-side by
  `ir.asset` / `assetsbundle.py`; **no Node build step is required** to run
  Odoo.
- Modules contribute files to bundles (`web.assets_backend`,
  `web.assets_frontend`, `web.assets_unit_tests`, ...) via the `assets` key
  of their manifest.
- Extension is done through **registries** (`registry.category("fields")`,
  `"views"`, `"services"`, `"actions"`, ...) and `patch()`.
- Talks to the server via JSON-RPC (`orm` service -> `/web/dataset/call_kw`)
  and receives live updates through the `bus` websocket.
- JS unit tests use **Hoot** (`/web/tests`); end-to-end UI flows use
  **tours** (`web_tour`) driven by `HttpCase.start_tour()` with headless
  Chrome.

## 9. Storage

- **PostgreSQL**: all business data, one database per tenant. Odoo creates
  and migrates the schema itself (no separate migration tool).
- **Filestore**: binary attachments (`ir.attachment`) are stored on disk in
  `<data_dir>/filestore/<dbname>/`. `--data-dir` (default
  `~/.local/share/Odoo` on Linux, `~/Library/Application Support/Odoo` on
  macOS) also holds sessions. **Back up the database and the filestore
  together.**
- **Caches**: ORM cache per transaction, `ormcache` per registry (invalidated
  across workers via the database), asset bundles cached as attachments.

## 10. External interfaces

| Interface | Endpoint | Notes |
| --- | --- | --- |
| Web client JSON-RPC | `/web/dataset/call_kw/<model>/<method>` | Session-authenticated, internal use. |
| JSON-2 API | `/json/2/<model>/<method>` | `rpc` addon. Bearer API key; preferred for integrations. |
| XML-RPC / JSON-RPC (legacy) | `/xmlrpc`, `/xmlrpc/2/*`, `/jsonrpc` | `rpc` addon. Deprecated since Odoo 19; prefer JSON-2. |
| Controllers | any `@http.route` | Website pages, portal, webhooks, payment callbacks. |
| Email | `mail` gateway (fetchmail / `mail.thread.message_process`) | Incoming email creates/updates records. |
| Websocket | `/websocket` | Real-time bus (gevent port). |

## 11. Where to look next

- `skills/odoo-guidelines/` - house rules for Python/XML (with a table of
  "read this when ...").
- `skills/odoo-web-guidelines/` - house rules for JS/Owl/SCSS.
- `skills/odoo-git/` and `skills/odoo-stable-policy/` - commits, branches,
  and what is allowed on a stable branch like `20.0`.
- `odoo/addons/base/models/` - read `ir_model.py`, `ir_ui_view.py`,
  `res_partner.py` to see the framework from the inside.
- Official developer docs: <https://www.odoo.com/documentation/master/developer.html>
- Companion documents: `DEVELOPER_GUIDELINES.md` and `DEPLOYMENT.md`.
