---
title: "Odoo 20.0 - Developer Guidelines"
---

# Odoo 20.0 - Developer Guidelines

> A condensed onboarding guide. The authoritative, detailed house rules live
> in the repository under `skills/` (they are written for AI agents **and**
> humans):
>
> | Topic | Source of truth |
> | --- | --- |
> | Python, ORM, XML, security, tests | `skills/odoo-guidelines/SKILL.md` + `guidelines/*.md` |
> | JavaScript, Owl, SCSS, JS tests | `skills/odoo-web-guidelines/SKILL.md` + `guidelines/*.md` |
> | Commits, branches, pull requests | `skills/odoo-git/SKILL.md` |
> | What may change on a released branch | `skills/odoo-stable-policy/SKILL.md` |
> | Security review | `skills/odoo-security/SKILL.md` |
> | Code review checklist | `skills/odoo-review/SKILL.md` |
>
> Also: `CONTRIBUTING.md` and <https://github.com/odoo/odoo/wiki/Contributing>.

## 0. First: know which branch you are on

`20.0` is a **released (stable)** version:

```sh
grep '^version_info' odoo/release.py
# version_info = (20, 0, 0, FINAL, 0, '')   -> FINAL = stable policy applies
```

On a stable branch:

- Only **bug fixes** (and localizations). Features and improvements go to `master`.
- **No data-model changes**: do not add, remove or change the type of stored columns.
- **Do not change public method signatures** (methods without `_` prefix); avoid changing private ones too.
- **Keep XML ids**; do not edit existing translatable source strings (not even typos).
- The fix must work on a database that is **not updated** (`-u`): Python/JS
  may not rely on a modified view, template or data record.
- Keep the diff minimal; no reformatting or cosmetic changes.

A fix merged in the oldest affected stable branch is forward-ported by bots to newer branches.

## 1. Getting set up for development

See `DEPLOYMENT.md` section 2 for the full local setup. Short version:

```sh
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
createdb odoo-dev   # PostgreSQL must be running
./odoo-bin -d odoo-dev -i base --dev=all
```

Useful development flags:

| Flag | Effect |
| --- | --- |
| `--dev=all` | Enables `reload` (restart on Python change), `qweb`, `xml` (read views from files, no `-u` needed for view edits), `access` (log access errors with details). |
| `-u my_module` | Update a module (needed after changing fields or data files without `--dev=xml`). |
| `--stop-after-init` | Exit after install/update/tests instead of serving. |
| `--log-level=debug` / `--log-sql` | More logging / log every SQL query. |
| `?debug=1` (URL) | Developer mode in the web client (technical menus, view metadata). `?debug=assets` serves unminified JS. |
| `./odoo-bin shell -d odoo-dev` | Python REPL with `env` ready (`env['res.partner'].search([])`). Remember `env.cr.commit()` if you want to persist. |
| `./odoo-bin scaffold my_module /path/to/addons` | Generate a module skeleton. |

## 2. Where does my code go?

Decide before you write code (`skills/odoo-guidelines/guidelines/architecture.md`):

1. **An existing module owns the concern** -> extend it (invoicing -> `account`).
2. **Reusable capability, no owner** -> a new module depending only on what it needs.
3. **Connects two apps** -> a **bridge** module `<app>_<app>` with `auto_install`
   (e.g. `sale_stock`), or the existing module that already depends on both.

Never put a reusable capability inside a business app: `depends` is the install footprint.

For your own custom modules, **do not modify core files**: create a separate
addons directory and add it to `--addons-path`. Extend core behavior with
`_inherit`, view inheritance, and JS `patch()`.

## 3. Module structure and naming

- Directories: `models/`, `views/`, `controllers/`, `data/`, `security/`,
  `static/`, optional `wizard/`, `report/`, `tests/`, `populate/`.
- **One model per file**, file named after the model: `res_partner.py`,
  `sale_order_line.py` (also when only extending with `_inherit`).
- XML suffixes: `*_views.xml` (backend views), `*_templates.xml` (QWeb/portal),
  `*_menus.xml`, `*_data.xml`, `*_demo.xml`.
- Security: `security/ir.access.csv` (access rights) and
  `security/<module>_security.xml` (groups).
- All file/dir names: lowercase `[a-z0-9_]`.

## 4. Python and ORM rules (highlights)

### Naming and layout
- Model names singular with dots: `sale.order.line`. Class name in CamelCase: `SaleOrderLine`.
- Many2one fields end with `_id`, x2many with `_ids`.
- Method name prefixes: `_compute_<field>`, `_inverse_<field>`, `_search_<field>`,
  `_onchange_<field>`, `_check_<constraint>`, `action_<verb>` (buttons),
  `_default_<field>`.
- Class layout order: private attributes (`_name`, `_description`, `_inherit`,
  `_order`) -> default methods -> fields -> constraints/indexes -> compute/inverse/search
  -> onchange -> constraints methods -> CRUD overrides -> actions -> business methods.

### Imports
```python
from odoo import Command, api, fields, models
from odoo.exceptions import UserError, ValidationError
```

Import order (enforced by ruff isort): stdlib, third-party, `odoo`, then `odoo.addons.*`.

### Recordsets
- Methods work on recordsets of any size: loop with `for record in self:`,
  or use `ensure_one()` when exactly one is required.
- Use `filtered`, `mapped`, `sorted`, `grouped` instead of manual loops where it reads better.
- Write x2many values with `Command`: `Command.create({...})`, `Command.link(id)`, `Command.set(ids)`.
- Pass behavior through `with_context(...)`, never by mutating `self.env.context`.

### Computes, onchange, constraints
- Declare every dependency in `@api.depends(...)`; assign a value to **every**
  record in the compute (including the "else" case).
- Prefer computed fields with `store=True, readonly=False` over `@api.onchange`.
- Validation: `@api.constrains` raising `ValidationError`, or a SQL `models.Constraint`.
- End `_order` on a unique field (e.g. `'date desc, id desc'`) to get a deterministic order.

### Overrides
- Always call `super()` and change only what differs.
- Logic that must run for every create/update/delete goes in `create`
  (decorated `@api.model_create_multi`, receives a list of dicts), `write`, or
  `@api.ondelete(at_uninstall=False)` - not in a button or onchange.
- Set a state, never flip it: `action_archive()` sets `active=False`; avoid toggles.

### Transactions and SQL
- **Never call `cr.commit()`** in business code: the framework manages
  transactions; tests and request retries depend on that.
- Do not swallow exceptions broadly (`except Exception: pass`); use `savepoint()`
  if you must recover from a failing sub-operation.
- Prefer the ORM. With raw SQL: use `SQL(...)` / parameters (never string
  formatting with user input), `flush_model()` before reading, and
  `invalidate_model()` after writing.

### Translations
- Wrap user-facing static strings with the environment's translator:
  `self.env._("Order %s is locked", order.name)`.
  Never translate dynamic content or f-strings: `self.env._(f"...")` is wrong.

### Performance
- No ORM calls (`search`, `create`, `read_group`, ...) inside loops over
  records; batch them (`create(vals_list)`, `_read_group`, one `search` with `in`).
- Use `search_fetch(domain, field_names)` when you read the results right after.
- Never read an unbounded x2many (`message_ids`, followers, logs) just to count
  or filter; use `search_count` / a domain instead.

## 5. Security

- Access rights in this version use the unified **`ir.access`** model, in
  `security/ir.access.csv`:

  ```csv
  id,name,model_id,group_id/id,operation,domain
  access_book_user,book user,library.book,base.group_user,r,
  access_book_manager,book manager,library.book,my_module.group_manager,crud,
  restrict_book_company,book multi-company,library.book,,crud,"[('company_id', 'in', company_ids)]"
  ```

  - `operation` is a subset of `crud`. Rows **with** a group grant (OR-ed);
    rows **without** a group restrict everyone (AND-ed).
  - Every new model needs at least one permission row, otherwise nobody can access it.
  - Be very careful granting `c`/`u`/`d` to `base.group_portal`, `base.group_public`
    or `base.group_everyone`.
- `sudo()` bypasses all checks: use it as narrowly as possible, and never on
  data derived from user input without validating it.
- Controllers: choose `auth=` deliberately (`user`, `public`, `none`, `bearer`);
  `type='http'` POST routes are CSRF protected - keep it that way.
- Never use `eval`; use `odoo.tools.safe_eval` when evaluating expressions.
- Do not build SQL or HTML from strings with user input; use `SQL()` and
  QWeb/`Markup` escaping.

## 6. XML: views, actions, data

- Record ids: `<model_name>_view_<type>` (e.g. `sale_order_view_form`),
  `<model>_action`, `<module>_menu_<name>`.
- Extend views by **name anchors**, never by position:

  ```xml
  <record id="view_partner_form_inherit_library" model="ir.ui.view">
      <field name="name">res.partner.form.inherit.library</field>
      <field name="model">res.partner</field>
      <field name="inherit_id" ref="base.view_partner_form"/>
      <field name="arch" type="xml">
          <field name="email" position="after">
              <field name="library_card_number"/>
          </field>
      </field>
  </record>
  ```

  Bad: `<xpath expr="//group[2]/field[3]" ...>` - breaks when anyone else edits the view.
- Use `noupdate="1"` only for data that users are expected to customize.
- Order in `__manifest__.py` `data` matters: groups/security, then data, views,
  and menus last (they reference actions).

## 7. Frontend (JS / Owl / SCSS)

Read `skills/odoo-web-guidelines/` before touching `static/`. Key points:

- Code lives in `static/src/`, tests in `static/tests/`; vendored libs in `static/lib/` (do not edit).
- ES modules with `@module/...` imports; add files to bundles through the manifest `assets` key.
- Components are **Owl** classes with a co-located XML template (`t-name="module.ComponentName"`).
- Extend via registries (`registry.category("fields").add(...)`) or `patch(Class.prototype, {...})`.
- Use services (`useService("orm")`, `"action"`, `"notification"`, `"dialog"`) rather than direct RPC.
- SCSS: use Bootstrap utility classes and existing variables before writing new CSS.

## 8. Testing

### Python tests

```python
from odoo.tests import tagged
from odoo.addons.base.tests.common import BaseCommon


@tagged('post_install', '-at_install')
class TestLibraryBook(BaseCommon):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.book = cls.env['library.book'].create({'name': 'Dune'})

    def test_archive_book_keeps_open_loans(self):
        self.book.action_archive()
        self.assertFalse(self.book.active)
```

- Base classes: `TransactionCase` / `BaseCommon` (rolled back after each test),
  `HttpCase` (browser/HTTP, tours).
- File must be `tests/test_*.py` **and** imported in `tests/__init__.py`, otherwise it is silently skipped.
- Tag exactly one of `post_install` (default) or `at_install`.
- Build shared records once in `setUpClass`.
- Wrap expected error logs in `with mute_logger('odoo.models'):`.
- A bug fix comes with a test that **fails without the fix**. Check it.
- Time-dependent tests: use `self.mock_datetime_and_now(dt)` instead of bare `freeze_time`.

### Running tests

```sh
# Install the module and run its tests on a throwaway database
./odoo-bin -d test_db -i my_module --test-enable --stop-after-init

# Run a selection (module, class, method)
./odoo-bin -d test_db -u sale --test-tags /sale:TestSaleOrder.test_invoice_flow --stop-after-init

# Tags syntax: [-][tag][/module][:class][.method], comma separated
./odoo-bin -d test_db -u stock --test-tags '/stock,-slow' --stop-after-init
```

Check the final `... of N tests` line: a wrong tag selects nothing without an error.

### JS tests

- Unit tests (Hoot): open `http://localhost:8069/web/tests` while logged in, or
  run them through the Python `WebSuite`.
- Tours (end-to-end): defined in JS (`registry.category("web_tour.tours")`),
  launched from Python with `self.start_tour("/odoo", "my_tour", login="admin")`.
  Requires Chrome/Chromium installed.

## 9. Linting and style

- Python is checked with **ruff** using `ruff.toml` at the repo root:

  ```sh
  pip install ruff
  ruff check addons/my_module
  ```

- Do not reformat code you are not changing (especially on stable).
- Comments: explain *why*, not *what*; plain ASCII punctuation (no curly quotes or em dashes) in comments, strings and commit messages.

## 10. Git workflow

### Commit message format

```
[FIX] sale: keep discount when duplicating an order

Steps to reproduce:
- Create a quotation with a discounted line
- Duplicate it

The discount is lost on the copy. It should be kept.

The discount field was declared with copy=False.

After this commit, the discount is copied with the line.

opw-1234567
```

- Header: `[TAG] module: imperative summary`, ~50 chars, no trailing period.
- Tags: `[FIX]`, `[IMP]`, `[REF]`, `[ADD]`, `[REM]`, `[MOV]`, `[REV]`, `[PERF]`, `[CLN]`, `[LINT]`, `[I18N]`.
- Body explains **why** (for fixes: steps to reproduce, actual vs expected), wrapped at ~72 chars.
- Trailers last: `task-123`, `opw-123`, `Fixes #123`, `Co-authored-by: ...` (people only).

### Branches and PRs

- Target the **oldest supported version** that has the bug; bots forward-port.
- Branch name: `<target>-<topic>`, e.g. `20.0-sale-discount-copy`.
- One logical change per commit, ideally one module per commit.
- Rebase on the target (never merge it in); squash fixups; push with `--force-with-lease`.
- External contributors sign the CLA once (see `doc/cla/`).

## 11. Pre-PR checklist

- [ ] Right branch (stable = bug fix only, minimal diff)?
- [ ] Code in the module that owns the concern?
- [ ] `super()` called in overrides; batch-safe (`for rec in self`)?
- [ ] No ORM calls in loops; no `cr.commit()`; no unsafe SQL/`sudo()`?
- [ ] New model has `ir.access` rows?
- [ ] View inheritance anchored on names?
- [ ] User-facing strings translated with `self.env._()`?
- [ ] Test added that fails without the fix, and passes with it?
- [ ] `ruff check` clean on touched files?
- [ ] Commit message follows the format and explains why?
