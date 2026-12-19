---
title: "08 - Configuration Toolkit"
---

# 08 - Configuration Toolkit (no code)

> Consultant Path, chapter 8 of 11. Previous: [07 - Other Apps](07-other-apps.md). Next: [09 - Implementation Methodology](09-implementation-methodology.md). Back to the [learning path](README.md).

A functional consultant's job is to make Odoo fit a business without writing code wherever possible. This chapter is your toolbox: every tool below is used from the web interface, by an administrator, and survives upgrades far better than custom code. All menu paths were checked against the Odoo 20.0 Community source code in this repository. When a path depends on which apps are installed, it is described generically.

Throughout the chapter we configure **Maple Seating Co.**, a fictional office-chair maker that sells B2B, runs a showroom with a Point of Sale (POS) and sells online. It has two companies in one database: **Maple Seating Co.** (main company: manufacturing, B2B sales, web shop) and **Maple Seating Retail** (the showroom).

## What you will learn

- How companies, users, groups and access levels fit together, including the new unified `ir.access` access model in 20.0.
- Where the global settings live and what developer mode unlocks.
- How to set up languages, currencies, countries and units of measure.
- How to import and export data safely, including updates and relations.
- How to tailor screens without code: optional columns, saved filters, dashboards, properties and custom fields.
- How to automate with automation rules, server actions, scheduled actions, email templates and activities.
- How to brand documents and control numbering.
- How to decide between configuring, customizing and changing the process.

Jargon used everywhere: a **model** is a type of business record (for example `sale.order` = sales orders, `res.partner` = contacts). A **field** is one piece of data on a model. A **record** is one row (one order, one contact). A **domain** is a filter written as a list of conditions, for example `[('state', '=', 'sale')]`.

## 1. Companies and multi-company

**What it is.** A company (`res.company`) is a legal entity with its own address, currency, logo, fiscal settings and documents. One database can hold several companies; a company can also have **branches** (the company form has a "Branches" tab, backed by the "Parent Company" field).

**When to use it.** Use separate companies when entities have separate legal books, tax numbers or document headers. Do not create a company just to separate teams - use sales teams, warehouses or analytic accounts instead.

**How.** Settings > Users & Companies > Companies, or the "Manage Companies" button in Settings > General Settings (Companies block). On each user, the Access Rights tab shows "Companies" (allowed companies) and "Default Company" once more than one company exists. Users with several allowed companies get a company switcher in the top bar; the companies ticked there are the "active" companies and drive what the user sees.

**How records are separated.** Most business records carry a `company_id`. Odoo ships multi-company restrictions as `ir.access` rows without a group (see section 2), for example the standard rule on sales orders is `[('company_id', 'in', company_ids)]`, where `company_ids` means "the companies the user currently has active". Records with an empty company (many products, contacts) are shared by all companies.

**Inter-company basics.** Selling between your own companies (Retail buying chairs from the main company) is technically just a sale in one company and a purchase in the other, with each company being a contact of the other. The setting "Inter-Company Transactions" in General Settings, which generates the mirror documents automatically, installs a module that is **not** in this repository (Enterprise only).

**Maple Seating example.** Create "Maple Seating Retail" with its own address and logo. Give showroom staff only Retail as allowed company; give the finance controller both companies so she can switch.

**Pitfall.** Records created while the wrong company is active end up in the wrong company. Train users to check the company switcher, and decide early which master data (products, customers) is shared versus company-specific.

## 2. Users, groups and access rights

### Users and roles

**What it is.** A user (`res.users`) is a login linked to a contact. Three kinds exist:

- **Internal users** - employees using the back end. The user form has a "Role" field with the values Light, User and Administrator.
- **Portal users** - external people (customers, vendors) who see only their own documents on the website portal (quotes, invoices, orders). Flagged with an "External user" ribbon.
- **Public user** - the technical, anonymous visitor of your website. You never log in as it.

**How.** Settings > Users & Companies > Users (also "Manage Users" in General Settings). Portal access is granted from a contact via the "Grant portal access" action (buttons "Grant Access", "Revoke Access", "Re-Invite"), provided by the `portal` module. Under Settings > General Settings > Permissions, "Default Access Rights" defines what new users receive.

About roles: "Administrator" gives the settings group; "User" is a regular internal user; "Light" users only hold a small set of basic groups (in the code, groups declared "light", such as the basic internal-user group). Giving a Light user any app access level turns them into a regular User.

### Groups, privileges and access levels per app

**What it is.** A **group** (`res.groups`) is a bundle of permissions. Groups can **imply** other groups (Sales "Administrator" implies "User: All Documents", which implies "User: Own Documents Only"). In 20.0, groups belonging to the same app are gathered under a **privilege** (`res.groups.privilege`, shown in menus as "Scopes"). On the user form, the Access Rights tab shows one line per privilege (for example "Sales") with a dropdown of its groups, so you pick one *access level* per app. Groups without a privilege appear under "Extra Rights" in developer mode.

**How.** The level per app is set on the user form. In developer mode you also get:

- Settings > Users & Companies > Groups - a group form with tabs Users, Dependencies, Access Rights, Menus, Views, Settings (where "Scope" links the group to a privilege).
- Settings > Technical > Security > Scopes, and Settings > Technical > Security > Access Rights.
- On a user form, smart buttons "Groups" and "Access Rights" listing everything that applies to that user.

### The unified `ir.access` model (new in 20.0)

Older Odoo versions had two mechanisms: "access rights" (`ir.model.access`, per-model create/read/write/delete) and "record rules" (`ir.rule`, domain filters). In 20.0 both are replaced by a single model, `ir.access` ("Access Rights" in the menu). Modules declare it in `security/ir.access.csv` with the columns `id,name,model_id,group_id/id,operation,domain`. Real rows from the Sales app:

```csv
sale_order_personal_rule,Personal Orders,sale.order,sales_team.group_sale_salesman,cru,"['|',('user_id','=',user.id),('user_id','=',False)]"
sale_order_see_all_1,All Orders,sale.order,sales_team.group_sale_manager,crud,
sale_order_comp_rule,Sales Order multi-company,sale.order,,crud,"[('company_id', 'in', company_ids)]"
```

How to read it:

- `operation` is a subset of `crud` (Create, Read, Update, Delete); the form shows four checkboxes.
- **With a group** the row is a **Permission** (green ribbon): it grants the operations, limited to records matching its domain. Permissions are combined with OR - a user in several groups gets the union.
- **Without a group** the row is a **Restriction** (orange ribbon): it applies to everyone and cannot be bypassed. Restrictions are combined with AND.
- **Default deny**: if no permission covers an operation, it is refused. The error message even lists which groups would allow it.
- Domains can use `user`, `company_id`, `company_ids` and `time`.

So above, a salesperson can create/read/update only their own or unassigned orders, a manager can do everything, and nobody sees orders of companies they have not activated.

Standard rows (those coming from a module) are read-only. Their form has a "Customize" button that archives the original and opens an editable copy - so your change is visible and reversible (filter "Custom" in the list).

**When you need a developer.** Choosing an access level per app is pure consultant work. Writing or customizing `ir.access` domains is technically possible in the UI, but involves domain syntax, interactions between OR-ed permissions and AND-ed restrictions, and performance; mistakes either leak data or block users. Ask a developer (or at least have one review) when a requirement says "users must only see records where...", and ship such rules in a module so they are versioned and tested.

### Passwords, 2FA and logging in as someone else

- Each user changes their password from their preferences (Security tab, "Change password"); administrators can reset it from the user list.
- **Two-factor authentication** (2FA) comes from `auth_totp`: each user can click "Enable 2FA" on their Security tab and use an authenticator app. With `auth_totp_mail` the General Settings gain "Enforce two-factor authentication" with the policy "Employees only" or "All users".
- **"Log in as another user"** does not exist as a UI feature in Community 20.0. What exists is "Become Superuser" in the developer tools menu and "Log in as superuser" on the login page in developer mode - for administrators troubleshooting, not for impersonating a colleague. To test what a user sees, use a test user with the same access levels.

**Maple Seating example.** Showroom cashiers: role User, only Point of Sale access, allowed company Retail. B2B sales reps: Sales "User: Own Documents Only". Sales manager: Sales "Administrator". Key customers get portal access to download their invoices.

**Pitfall.** Giving everyone "Administrator" to "save time". It exposes all settings and data, and makes it impossible to test real user experience before go-live.

## 3. General settings and developer mode

**What it is.** The Settings app (Settings > General Settings) gathers configuration per app: each installed app adds its own section. Many checkboxes simply activate a group (for example "Units of Measure & Packagings") or install a module.

**Developer mode** (also called debug mode) shows technical menus and tools. Activate it with "Activate the developer mode" at the bottom of General Settings, or by adding `?debug=1` to the URL (for example `http://localhost:8069/odoo?debug=1`). It unlocks:

- The Settings > Technical menu (views, actions, fields, sequences, scheduled actions, security, email templates, activity types...).
- The Groups menu and group details on users.
- A bug icon menu on every screen with: "Fields" of the model, "Access Rights" of the model, "Filters", "Action", the current "View", "Data" and "Metadata" of a record (including its external ID), "Set Default Values", "Attachments", "Become Superuser", "Leave Debug Mode".
- Field technical names when hovering a field label.

**Maple Seating example.** The consultant works in developer mode; end users never need it.

**Pitfall.** Developer mode makes it easy to change technical records (views, actions) that will be overwritten or conflict on upgrade. Look freely, change carefully.

## 4. Languages, translations, currencies, countries, units of measure

**Languages.** Settings > General Settings > Languages block: "Add Languages" and "Manage Languages" (also Settings > Translations > Languages in developer mode). Each user and each contact has a language; documents and emails to a customer are rendered in the contact's language. Translatable fields (product names, email template bodies) show a language button in the form to enter each translation.

**Currencies.** Currencies (`res.currency`) and their rates live in Invoicing (or Accounting) > Configuration > Accounting > Currencies when the accounting app is installed. Activating a second currency enables multi-currency; rates must be kept up to date.

**Countries.** Contacts > Configuration > Localization > Countries (and Country Group). Country records drive address format, states and, through the fiscal localization, taxes.

**Units of measure.** Enable "Units of Measure & Packagings" in the Inventory settings; then Inventory > Configuration > Products > "Units & Packagings". In 20.0 a unit is defined relative to a "Reference Unit" with a "Contains" quantity (for example "Pack of 6" contains 6 Units).

**Maple Seating example.** Install French for Canadian customers, activate CAD and USD next to the company currency, and create a unit "Pallet of 10" (contains 10 Units) for B2B shipments of chairs.

**Pitfall.** Changing units or currencies after transactions exist. Decide them before go-live; most cannot be changed once used.

## 5. Data import and export

**What it is.** The `base_import` module adds an "Import" entry to the gear (actions) menu of list and kanban views. It accepts `.csv`, `.xls`, `.xlsx`, `.xlsm` and `.ods`. Several apps provide a ready-made template on the import screen ("Template for Contacts", "Template for Quotations", product templates...). Under Settings > General Settings > Permissions (developer mode), "Import & Export" controls this feature.

**How.**

1. Open the list (for example Contacts), gear menu > Import, then "Upload" the file.
2. Odoo maps each column to a field; fix unmapped columns. For relations, choose what to do under "When a value cannot be matched".
3. Click "Test" first, read the messages, then "Import". Large files can be imported in batches ("Batch size").

**External IDs.** Every record can have an **external ID** (XML ID), a stable text key like `__import__.cust_0042` or `sale.email_template_edi_sale`. Use an `id` column in your file: if the ID already exists, the row **updates** that record; otherwise it creates it and stores the ID. This is how you re-import corrections without creating duplicates. In developer mode, Settings > Technical > Sequences & Identifiers > External Identifiers lists them.

**Importing relations.** For a many2one column (for example a contact's company or a product's category) you can match by name (`Category`), by external ID (`Category/External ID`) or by database ID (`Category/Database ID`). External IDs are the most reliable. One-to-many lines (order lines) go on extra rows below the parent row, with the parent columns left empty.

**Exporting.** Select records in a list, then gear menu > Export. The export dialog lets you pick fields, save an export template, and choose the format. The switch "Updatable fields only" produces an **import-compatible export**: column headers and values that can be re-imported (with the `id` column). The standard way to mass-update is: export with "Updatable fields only", edit in a spreadsheet, re-import.

**Typical go-live import order** (details in [09 - Implementation Methodology](09-implementation-methodology.md)): companies and settings, users, chart of accounts and taxes (usually from the localization), contacts (companies first, then people), product categories, products and units, pricelists, vendor prices, then opening balances: stock quantities, open receivables and payables, open orders.

**Maple Seating example.** Import 800 B2B customers from the old CRM with an `id` column like `legacy_cust_<number>`, then products with `Product Category/External ID`. A week later, re-import the corrected file - same IDs, so records are updated, not duplicated.

**Pitfall.** Importing without external IDs, then re-importing: you get duplicates. And never import into production before a full test import on a copy.

## 6. Customizing views without code

**List view optional columns.** Many list views have extra columns hidden by default; the toggle icon at the right end of the column header row shows or hides them, per user.

**Filters, group by, favorites.** The search bar dropdown has three columns: "Filters" (including "Custom Filter..." to build any domain), "Group By" (including custom grouping) and "Favorites". "Save search" stores the current filters and grouping under a name, optionally as "Default filter". Favorites are `ir.filters` records; in developer mode (Settings > Technical > User Interface > User-defined Filters) you can share one with specific users, or with everyone by leaving "Users" empty.

**Dashboards.** The `spreadsheet_dashboard` module adds a Dashboards app with ready-made spreadsheet dashboards (for example Sales, installed automatically with `sale`). Dashboards > Configuration > Dashboards lets you publish/unpublish dashboards and restrict them by "Access Groups" and "Companies". Creating or editing dashboard spreadsheets requires the spreadsheet editor, which is not in this repository (Enterprise only).

**Properties fields.** Properties are light, dynamic fields that users add without developer mode, stored in a single JSON field. Their definition belongs to a "parent" record, so different records can have different properties:

- Products: defined per product category ("Product Properties").
- CRM leads: defined per sales team; project tasks: per project; transfers: per operation type.
- Contacts: one global definition for all contacts (via `properties.base.definition`).

Use the form's gear menu "Edit Properties", then "Add Property". Properties can be searched and grouped on, but they are not real database columns, so they cannot be used everywhere a regular field can (for example in complex reports or `ir.access` domains).

**Custom fields (developer mode).** Settings > Technical > Database Structure > Fields (or the "Fields" item of the bug menu) lets you create a real field; its name must start with `x_`. You then still need to place it on a view, which means editing a view arch - XML - in Settings > Technical > User Interface > Views.

Why be careful: custom fields and inherited views created in the UI are not in any module, so they are not versioned, not tested, not reviewed, and can break when the standard view they extend changes in an upgrade. Prefer properties for "just information" fields; prefer a small custom module (or Studio, Enterprise only) when a field drives logic or appears on many views.

**Maple Seating example.** Product category "Office Chairs" gets properties "Seat fabric", "Max user weight (kg)" and "Armrest type". Sales reps save a favorite "My open quotes > 5,000" and show the optional column "Expiration".

**Pitfall.** Using properties for data you will need in accounting reports or automation conditions. If it matters to processes, it deserves a real field.

## 7. Automation without code

### Automation rules (`base_automation`)

**What it is.** "If this happens on a record, do that." Settings > Technical > Automation > Automation Rules. A rule has a model, a **trigger**, optional conditions, and one or more **actions**. Triggers verified in 20.0:

| Group | Triggers |
|---|---|
| Values | Stage is set to, User is set, Tag is added, State is set to, Priority is set to |
| Lifecycle | On create, On create and edit, On update (deprecated), On archived, On unarchived, On deletion |
| UI | On UI change (form edits before saving; code actions only) |
| Time-based | Based on date field, After creation, After last update (with Delay, Delay unit, Delay mode) |
| Messages | On incoming message, On outgoing message (models with chatter) |
| External | On webhook (Odoo exposes a URL; external systems call it) |

Conditions: "Before Update Domain" (record must match before the change) and "Apply on" (must match after). Time-based rules run through the scheduled action "Automation Rules: check and execute".

Actions are server actions, with types: Update Record, Create Record, Duplicate Record, Execute Code, Send Webhook Notification, Multi Actions, plus (from `mail`) Send Message (emails using a template), Log Note, Add Followers, Remove Followers, Create Activity, and (from `sms`) Send SMS.

### Server actions, scheduled actions

- **Server actions** (`ir.actions.server`, Settings > Technical > Actions > Server Actions) are the reusable "do that" part. With "Create Contextual Action" a server action appears in the gear menu of the model's views, so users can run it on selected records ("Run" tests it manually).
- **Scheduled actions** (`ir.cron`, Settings > Technical > Automation > Scheduled Actions) run a server action periodically ("Execute Every" N minutes/hours/days...). "Run Manually" helps testing.

"Execute Code" is Python: it is a developer tool, even if it is typed in a form.

### Email templates and activities

- **Email templates** (`mail.template`, Settings > Technical > Email > Email Templates) define subject, recipients, body and attached reports for a model ("Applies to"). Subject and recipient fields accept placeholders like `{{ object.name }}`; in the body editor, type `/` and choose "Field" ("Insert a field") to insert dynamic values. Standard templates exist, for example the quotation email of Sales.
- **Activity types** (Settings > Technical > Activities > Activity Types) define to-dos like Call, Email, Upload Document, with default delays and chaining. **Activity plans** (Activity Plans) schedule several activities in one click (for example an onboarding checklist).

**Maple Seating example.** Rule on Sales Order, trigger "State is set to" Sales Order, "Apply on" orders with an amount above 10,000: action Create Activity "Call" for the account manager to confirm the delivery slot, plus Add Followers (the production planner). A second rule, "Based on date field" = Expiration, delay -3 days, sends the "quote expires soon" email template.

**Pitfall.** Chains of rules triggering each other, and time-based rules on huge models. Document every rule (the "Description" field) and test on a copy.

## 8. Reports and documents

- **Document layout.** Settings > General Settings > Companies block > "Configure Document Layout": layout, font, colors, logo, header tagline, footer, company details, paper format - per company. In developer mode, "Edit Layout" opens the underlying view (that is code) and "Preview Document" shows a sample.
- **Report templates.** Each printable document is a report action (`ir.actions.report`), listed in Settings > Technical > Reporting > Reports. Changing its content means editing QWeb templates: developer work.
- **Paper formats.** Settings > Technical > Reporting > Paper Format: paper size, orientation, margins, header spacing, DPI.

**Maple Seating example.** Main company uses the maple-red primary color and the factory address; Retail uses the same layout with its own logo and showroom address in the footer.

**Pitfall.** Editing the layout view directly to "just move the logo" - the change is lost or conflicts on upgrade. Use the layout options first.

## 9. Sequences

**What it is.** A sequence (`ir.sequence`) generates document numbers: Settings > Technical > Sequences & Identifiers > Sequences. Fields include Prefix, Suffix, "Sequence Size" (padding), "Step", "Next Number", "Implementation" (Standard or No gap), Company, and subsequences per date range. Prefixes can contain date codes such as `%(year)s`, `%(y)s`, `%(month)s`.

Sales orders use the sequence with code `sale.order` (prefix `S`, size 5, giving S00001). Invoices are different: their numbers are computed per journal from the previous invoice (sequence mixin), not from `ir.sequence`, and changing them is an accounting decision.

**Maple Seating example.** Main company quotes become `MS/%(year)s/00001`; create a second sequence with the same code restricted to Retail with prefix `MSR/`.

**Pitfall.** Lowering "Next Number" below already-used numbers creates duplicates; legal documents often require gapless numbering.

## 10. Studio (Enterprise only)

Studio (`web_studio`, not present in this repository) is a drag-and-drop editor for fields, views, reports, automation and even new apps. It speeds up the same customizations as developer mode, with the same long-term costs: everything built is customization to maintain and to check on each upgrade.

## Hands-on exercises

Start a fresh database with demo data:

```bash
./odoo-bin -d consult --with-demo -i sale_management,stock,contacts,base_automation,spreadsheet_dashboard
```

Log in as `admin` / `admin`. Demo users include `demo` / `demo` (Marc Demo) and `portal` / `portal`.

1. **Second company.** Rename "My Company" to Maple Seating Co.; create Maple Seating Retail. Give Marc Demo both companies, default Retail.
   *Expected result:* logged in as `demo`, a company switcher appears in the top bar and Retail is active.
2. **Access levels.** As admin, set Marc Demo's Sales access to "User: Own Documents Only". Log in as `demo` and open Sales > Orders > Orders.
   *Expected result:* only orders where Marc is salesperson (or none assigned) are listed.
3. **Read `ir.access`.** Activate developer mode, open Settings > Technical > Security > Access Rights, filter Model = Sales Order, group by Type.
   *Expected result:* you see Permission rows (with groups) and the Restriction "Sales Order multi-company" (no group). Explain in one sentence each why a manager sees all orders but never another company's.
4. **Import with external IDs.** Export three contacts with "Updatable fields only" (XLSX), change their phone numbers, re-import with "Test" then "Import".
   *Expected result:* "3 records successfully imported", the contacts are updated and no duplicates exist.
5. **Properties.** On product category "All" (or a new "Office Chairs" category), use "Edit Properties" on a product form to add "Seat fabric" (selection: Mesh, Leather, Fabric).
   *Expected result:* every product of that category shows the property; you can group products by it.
6. **Saved filter.** In Sales, build "Custom Filter..." Total > 1,000 and state = Quotation, "Save search" as "Big quotes" with "Default filter".
   *Expected result:* the Sales list opens with that filter applied.
7. **Automation rule.** Create a rule on Sales Order, trigger "State is set to" Sales Order, action Create Activity (type To-Do, assigned to the salesperson, summary "Confirm delivery slot"). Confirm a quotation.
   *Expected result:* the order's chatter shows the planned activity.
8. **Sequence.** Change the Sales Order sequence prefix to `MS/%(year)s/` and create a quotation.
   *Expected result:* the new quotation is numbered like `MS/2026/000xx`.

## Decision guide

Consultants follow the order **standard -> configuration -> automation -> customization**, and only move down when the step above truly cannot meet a *validated* business need.

| Question | If yes | Typical tools | Cost and risk |
|---|---|---|---|
| Does the standard process already do it, maybe differently? | Change the process / train users | Demo, documentation | Lowest: no maintenance |
| Can a setting, master data or access level do it? | Configure | Settings, groups, sequences, layouts, templates | Low: upgraded by Odoo |
| Is it "show/track extra info"? | Light customization | Properties, optional columns, favorites | Low |
| Is it "when X, do Y" without logic? | No-code automation | Automation rules, templates, activities, scheduled actions | Medium: must be documented and retested |
| Does it need new logic, computed fields, record-level security, new reports or integrations? | Custom module by a developer | Python, XML, `ir.access` CSV, tests | High: code review, tests, migration at every upgrade |

```text
Requirement
  -> Is it a real business need (not "the old system did it")? -- no --> drop it
  -> Standard covers it?               -- yes --> adopt standard, adapt process
  -> Configuration covers it?          -- yes --> configure, document it
  -> No-code automation covers it?     -- yes --> automate, document, test
  -> Otherwise                         -->        specify a custom module (cost x maintenance)
```

Costs of customization to tell the client: every custom field, view, rule or module must be re-tested and often migrated at each major upgrade; it needs someone who understands it after the consultant leaves; and UI-made customizations (developer mode or Studio) are not versioned. Ask "what does it cost us *not* to have this?" before building it.

## Self-check

1. In 20.0, what replaces `ir.model.access` and `ir.rule`?
   <details><summary>Answer</summary>A single model, `ir.access`, declared in `security/ir.access.csv` (columns id, name, model_id, group_id/id, operation, domain) and managed in Settings > Technical > Security > Access Rights.</details>
2. How are `ir.access` rows with and without a group combined?
   <details><summary>Answer</summary>Rows with a group are permissions, OR-ed together (and across all the user's groups); rows without a group are restrictions applying to everyone, AND-ed together. Anything not permitted is denied.</details>
3. Where do you choose a user's access level for Sales, and what is a "privilege"?
   <details><summary>Answer</summary>On the user form, Access Rights tab: one dropdown per privilege (for example "Sales") listing its groups. A privilege (`res.groups.privilege`, menu "Scopes") groups the access levels of one app.</details>
4. How do you re-import corrections without creating duplicates?
   <details><summary>Answer</summary>Use an `id` (external ID) column, typically produced by an export with "Updatable fields only". Existing IDs update their records.</details>
5. When do you prefer a properties field over a custom `x_` field?
   <details><summary>Answer</summary>For informational data that varies by category/team/project and does not drive logic, reports or security. Properties need no developer mode and do not modify views.</details>
6. Name three automation rule triggers and three action types.
   <details><summary>Answer</summary>Triggers: for example State is set to, On create and edit, Based on date field, On webhook. Actions: Update Record, Create Activity, Send Message, Add Followers, Send Webhook Notification, Execute Code.</details>
7. Can an administrator "log in as" another user in Community 20.0?
   <details><summary>Answer</summary>No such UI feature exists. There is "Become Superuser" (developer tools) for admin troubleshooting; to test a user's view, use a test user with the same access levels.</details>
8. Why are invoices not numbered by an `ir.sequence` you can freely edit?
   <details><summary>Answer</summary>Invoice numbers are computed per journal from the previous invoice (sequence mixin in the accounting app); changing them affects legal numbering and is an accounting decision. Sales orders do use `ir.sequence` (code `sale.order`).</details>

## Further practice

- Odoo user documentation, "Applications": https://www.odoo.com/documentation/master/applications.html (look at the general settings, users and companies, and export/import pages).
- Odoo eLearning: https://www.odoo.com/slides (courses on administration and on each app).
- Rebuild exercises 2-3 for Maple Seating Retail: a cashier user who can use Point of Sale but cannot see any B2B sales order. Write down which access level you chose and which `ir.access` rows make it work.
- Write a one-page "configuration log" for Maple Seating listing every setting, automation rule and custom field you created, with the business reason. You will reuse it in [09 - Implementation Methodology](09-implementation-methodology.md).
