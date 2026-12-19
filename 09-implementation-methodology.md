---
title: "09 - Implementation Methodology"
---

# 09 - Implementation Methodology

> Consultant Path, chapter 9 of 11. Previous: [08 - Configuration Toolkit](08-configuration-toolkit.md).
> Next: [10 - Technical Primer for Consultants](10-technical-primer.md). Back to the [learning path](README.md).

## What you will learn

- The phases of an Odoo implementation project, and what you deliver in each.
- How to run discovery workshops and write requirements that can be tested.
- How to do a fit-gap analysis and choose between standard, configuration and customization.
- How to plan and run a data migration (import order, cleansing, rehearsals).
- How to test, train, go live, and support a client afterwards.
- Ready-to-use templates for each step.

Knowing the apps (chapters 02-07) and the toolkit (chapter 08) is not enough:
most failed ERP projects fail because of **project management, data and
people**, not because of software.

## 1. The project at a glance

```
 1. Discovery    2. Design      3. Build          4. Test          5. Deploy        6. Support
 ───────────►   ───────────►   ──────────────►   ─────────────►   ─────────────►   ──────────►
 workshops      fit-gap        configure         UAT scenarios    data cutover     hypercare
 process maps   solution doc   import data       fix & retest     go-live          handover
 requirements   project plan   customizations    training         go / no-go       improvements
```

| Phase | Goal | Main deliverables | Client involvement |
| --- | --- | --- | --- |
| 1. Discovery | Understand the business | Process maps, requirements log, scope | High: key users in workshops |
| 2. Design | Decide how Odoo will do it | Fit-gap analysis, solution design, plan and budget | Medium: validate decisions |
| 3. Build | Set Odoo up | Configured test database, data templates, specifications and customizations | Medium: fill data templates, answer questions |
| 4. Test | Prove it works for them | Test scenarios, test results, trained key users | High: key users test |
| 5. Deploy | Switch to Odoo | Cutover plan, production database, go/no-go decision | High |
| 6. Support | Stabilize and improve | Issue log, handover documents, improvement backlog | Medium |

Small projects (a few users, standard apps) run these phases in a few
weeks; large ones in many months. Many teams work **iteratively**: they
configure one process, show it, adjust, then move on, instead of designing
everything up front. The phases still exist; they are just repeated per
process or per app.

### Roles

| Role | Who | Responsibilities |
| --- | --- | --- |
| Project sponsor | Client manager / owner | Decides priorities and budget, signs off scope and go-live |
| Project manager (client side) | Client employee | Organizes people, chases data, owns the client's decisions |
| Key users | One per department | Explain the process, test, train colleagues |
| Functional consultant | You | Analysis, design, configuration, data migration, training material |
| Developer | Partner or in-house | Customizations from your specifications |
| Accountant | Client's accountant | Validates accounting configuration, opening balances, taxes |

A project without an available client project manager and key users is a
red flag: raise it early.

## 2. Discovery: understand the business

### 2.1 Before the first workshop

- Read what you can: the client's website, products, organization chart,
  current tools (spreadsheets, old software), volumes (orders per day,
  products, users, warehouses, companies, countries).
- Prepare a **questionnaire per process** (selling, buying, stock,
  production, invoicing, ...) and send it in advance.
- Ask for **real documents**: a quotation, an invoice, a delivery note, a
  purchase order, a price list, a stock report. They reveal more than any
  interview.

### 2.2 Running a workshop

Workshop agenda (2-3 hours, one process, key users of that process):

1. Goal of the session and scope (10 min).
2. Client describes the **current** process end to end with real examples (45 min).
3. You draw the process map live, asking "what happens next?" and "what if...?" (45 min).
4. Pain points and wishes: what is slow, error-prone, missing (20 min).
5. Quick demo of the standard Odoo flow for the same process (30 min).
6. Open questions and next steps (10 min).

Good questions to ask:

- "Show me the last one you did." (real case, not the ideal process)
- "What happens when it goes wrong?" (returns, cancellations, partial deliveries, late payments)
- "Who approves this, and above which amount?"
- "How many per day / month?" (volumes drive design choices)
- "Which reports do you look at every week? Show me."
- "Is this a legal obligation or a habit?"

### 2.3 Writing requirements

Record every requirement in a **requirements log** (a shared spreadsheet is
enough). Write each one so that it can be **tested**.

| ID | Process | Requirement | Priority | Source | Status |
| --- | --- | --- | --- | --- | --- |
| SAL-01 | Sales | Resellers get 10% off the public price on all chairs | Must | Sales manager, workshop 1 | Fit - pricelist |
| SAL-02 | Sales | Quotations above 5,000 need manager approval before sending | Should | Sales manager | Gap - to analyze |
| INV-03 | Inventory | Each Ergo Chair is tracked by serial number for warranty | Must | After-sales | Fit - serial tracking |

Bad: "The system must be easy to use for sales." Good: "A salesperson can
create and send a quotation for 3 products in under 2 minutes."

Use **MoSCoW** priorities: *Must* (no go-live without it), *Should*
(important, workaround possible), *Could* (nice to have), *Won't* (not in
this phase). Expect clients to call everything a "Must" at first: ask
"could you go live without it for 3 months?".

## 3. Design: fit-gap analysis

For each requirement, decide how it will be met, in this order of
preference (see the decision guide in [chapter 08](08-configuration-toolkit.md)):

| Category | Meaning | Cost and risk |
| --- | --- | --- |
| **Fit - standard** | Standard Odoo does it as is | Lowest |
| **Fit - configuration** | A setting, pricelist, route, access group, report layout... | Low |
| **Fit - automation** | Automation rule, server action, email template, scheduled action | Low to medium |
| **Process change** | The client adapts their way of working to standard Odoo | Low cost, needs change management |
| **Gap - customization** | Needs a custom module (developer) | High: build, test, and maintain at every upgrade |
| **Out of scope** | Not done in this project | - |

Fit-gap table (extends the requirements log):

| ID | Requirement | Solution | Category | Effort | Decision |
| --- | --- | --- | --- | --- | --- |
| SAL-01 | Reseller 10% discount | Pricelist "Resellers" assigned to reseller contacts | Configuration | 1 h | Approved |
| SAL-02 | Approval above 5,000 | Option A: process change (manager reviews quotations in a saved filter). Option B: custom approval step | Process change / Gap | 0.5 h / 3 days | Client chose A for phase 1 |
| PUR-04 | Order fabric from vendor with longest history | Vendor pricelists ordered by sequence; buyer picks | Standard | 0 | Approved |

Then write a **solution design document**: one section per process with
the "to-be" flow in Odoo, the configuration decisions (with reasons), the
customizations (with links to specifications - see [chapter 10](10-technical-primer.md)),
the reports, the user roles and access, and the open points. The client
signs it off before Build.

### Scope and estimates

- Estimate configuration, data migration, training and testing too, not
  only development. Data migration and testing are usually underestimated.
- Keep a **change request** process: new requirements after sign-off are
  logged, estimated and approved before they are built.

## 4. Build: configuration and customization

- Work in a **test database**, never directly in production.
- Configure in the order of dependencies: company, localization and
  accounting basics, users and access, products and partners settings,
  then each app (sales, purchase, inventory, manufacturing, ...).
- Keep a **configuration log**: every setting you change and why. It is the
  base of the handover documentation and lets you reproduce the setup.
- Show progress to key users often (weekly demos): it catches
  misunderstandings early.
- Developers build customizations from your specifications; you test each
  one against its acceptance tests before it reaches the client.

## 5. Data migration

Data migration is the riskiest part of most projects. Start early.

### 5.1 What to migrate

| Data | Usually migrated? | Notes |
| --- | --- | --- |
| Contacts (customers, vendors) | Yes | Clean duplicates first |
| Products, variants, units, categories | Yes | Decide product types and tracking before importing |
| Price lists, vendor prices | Yes | |
| Bills of materials, work centers | Yes, if manufacturing | |
| Chart of accounts | Usually from the localization package | Map old accounts to new ones with the accountant |
| Opening stock quantities (and values) | Yes | At cutover date, per location, lot/serial |
| Open sales orders, open purchase orders | Often | Only those not fully delivered/received |
| Open customer invoices and vendor bills | Yes | So payments can be matched later |
| Opening balances (trial balance) | Yes | As one opening journal entry, validated by the accountant |
| Full history of old orders and invoices | Rarely | Expensive; keep the old system read-only or export to an archive |

### 5.2 How to import

- Use the standard **import** feature (CSV or Excel files, see [chapter 08](08-configuration-toolkit.md)).
  Start from an export of an existing record in the right format
  ("import-compatible export") to get the exact column names.
- Give every imported record an **External ID** (an `id` column such as
  `maple_partner_0001`). Re-importing the same file then **updates** the
  records instead of creating duplicates, and other files can reference them.
- Import in dependency order:

```
 1. Company settings, currencies, taxes, payment terms
 2. Product categories, units of measure
 3. Contacts (companies first, then their individual contacts)
 4. Products and variants (then vendor prices, price lists)
 5. Bills of materials, work centers
 6. Opening stock (inventory adjustment / quantities per location)
 7. Open documents: sales orders, purchase orders, invoices, bills
 8. Opening balances (journal entry)
```

- The client's key users **own the data**: they fill and clean the
  templates; you check format and consistency.

### 5.3 Rehearse

Do at least **two full rehearsals** of the migration on a copy of the
target database. Time each step: the real cutover has a fixed window
(often a weekend). After each rehearsal, key users check samples: totals of
open invoices per customer, stock quantities per product, trial balance.

A copy of production for tests should be **neutralized** so it cannot send
emails or run payments: `./odoo-bin neutralize -d <copy>` (see the
[Run and Deploy Guide](reference/DEPLOYMENT.md)).

## 6. Test

### 6.1 Kinds of tests

| Test | Who | What |
| --- | --- | --- |
| Configuration test | Consultant | Each setting behaves as designed |
| Customization test | Consultant, then developer fixes | Each specification's acceptance tests |
| User acceptance test (UAT) | Key users | Complete business scenarios with real data |
| Migration validation | Key users + accountant | Migrated data is complete and correct |
| Performance / volume test | Consultant / technical team | Large projects: realistic volumes |

### 6.2 Test scenario template

Write end-to-end scenarios, not isolated clicks:

| Step | Who | Action | Expected result | OK? | Comment |
| --- | --- | --- | --- | --- | --- |
| 1 | Sales | Create quotation for reseller "Office Pro" for 10 Ergo Chair Black | Reseller price applied (10% off) | | |
| 2 | Sales | Confirm the quotation | Sales order created, delivery order created | | |
| 3 | Warehouse | Pick and validate the delivery, scanning 10 serial numbers | Stock decreases by 10, serials linked to the customer | | |
| 4 | Accounting | Create and post the invoice | Invoice total matches order; journal entry balanced | | |
| 5 | Accounting | Register the bank payment | Invoice status Paid | | |

Log every failure in an **issue log** (ID, scenario, description, severity,
owner, status). UAT ends when all *Must* scenarios pass and no blocking
issue remains: the client signs the UAT report.

## 7. Train

- **Train the trainers**: you train key users in depth; they train their colleagues.
- Train with **the client's own configured database and data**, not demo data.
- Make short, role-based guides: "Salesperson: create and send a quotation",
  "Warehouse: receive goods with serial numbers". Screenshots plus 5-10 steps.
- Train close to go-live (1-2 weeks before), otherwise people forget.

## 8. Deploy: go-live

### 8.1 Cutover checklist (example)

| When | Task | Owner |
| --- | --- | --- |
| D-14 | Final migration rehearsal passed, timings known | Consultant |
| D-7 | Users created with correct access; passwords/2FA process ready | Consultant |
| D-7 | Email servers, payment providers, printers configured in production | Consultant / IT |
| D-2 | Go / no-go meeting: UAT signed, issues closed, data ready, people trained | Sponsor |
| D-1 | Freeze the old system (no more entries) | Client PM |
| D-1 | Stock count at cutover date | Warehouse |
| D0 | Final data import: open documents, stock, opening balances | Consultant |
| D0 | Key users check samples and totals; sponsor signs off | Key users |
| D0 | Backup of production taken | IT |
| D+1 | Users start in Odoo; consultant on site / on call | All |

### 8.2 Go / no-go criteria

Go only if: all *Must* UAT scenarios passed, migrated data validated by key
users and the accountant, users trained and their access tested, and a
fallback plan exists (what to do if a critical process is blocked).

## 9. Support after go-live

- **Hypercare** (first 2-4 weeks): consultant available daily, quick fixes,
  daily check of the issue log with key users.
- Watch the first **month-end closing** closely with the accountant.
- Handover: configuration log, solution design, user guides, list of
  customizations, open improvement backlog.
- Collect improvements for a **phase 2** rather than changing everything
  during hypercare.
- Plan for **upgrades**: Odoo releases a new major version every year.
  Every customization must be checked and possibly rewritten at each
  upgrade, which is the main reason to keep them few.

## 10. Soft skills that make the difference

| Skill | In practice |
| --- | --- |
| Listening before proposing | Understand the problem behind the request ("why do you need this report?") |
| Saying "no" with an alternative | "Standard Odoo does it this way; it gives you X. A custom version would cost Y and Z at every upgrade." |
| Writing clearly | Requirements, decisions and specifications in writing, confirmed by the client |
| Managing expectations | Communicate what is in scope, what is not, and the impact of changes |
| Change management | Explain the *why* to users; involve key users; celebrate early wins |
| Business sense | Understand margins, cash flow, stock levels: the client's real concerns |

## 11. Exercise: discovery and fit-gap for Maple Seating

Read the notes below from a first workshop with Maple Seating, then:

1. Write 8-10 requirements in the requirements log format (ID, process,
   testable requirement, MoSCoW priority).
2. Do the fit-gap: for each requirement, propose a solution and category,
   using chapters 02-08.
3. List 3 questions you would ask in the next workshop.

> *Workshop notes (sales and warehouse):* "We send about 30 quotations a
> week to businesses. Resellers get 10% off. Big customers pay 30% upfront
> and the rest on delivery. We'd like customers to sign quotations online.
> Each Ergo Chair has a serial number for the 5-year warranty. When a chair
> is out of stock we assemble it from components; the workshop needs a
> list of what to build every morning. We reorder wheels when we have fewer
> than 200. Our old system printed delivery notes with our logo and we
> want the same. The boss wants to see sales per salesperson every Monday.
> The showroom sells chairs over the counter and the website should show
> real stock."

<details><summary>Example answers (partial)</summary>

| ID | Requirement | Solution | Category |
| --- | --- | --- | --- |
| SAL-01 | Resellers get 10% off on all products | Pricelist assigned to reseller contacts | Configuration (ch. 02) |
| SAL-02 | Some customers pay 30% upfront, rest on delivery | Down payment invoice from the sales order, then final invoice | Standard (ch. 02, 05) |
| SAL-03 | Customers can sign quotations online | Online signature on quotations via the customer portal | Configuration (ch. 02) |
| INV-01 | Each Ergo Chair tracked by serial number | Serial number tracking on the product | Configuration (ch. 04) |
| MRP-01 | Out-of-stock chairs are assembled from components | Manufacture route + bill of materials; MTO or reordering rule | Configuration (ch. 04, 06) |
| INV-02 | Reorder wheels below 200 units | Reordering rule (min 200) on the wheel product with Buy route | Configuration (ch. 03, 04) |
| GEN-01 | Delivery notes with company logo | Document layout / company letterhead | Configuration (ch. 08) |
| SAL-04 | Weekly sales per salesperson | Sales analysis report grouped by salesperson, saved as favorite; optional scheduled email | Standard / Automation (ch. 02, 08) |
| POS-01 | Showroom counter sales | Point of Sale with the same warehouse | Standard (ch. 07) |
| WEB-01 | Website shows real stock | eCommerce with stock availability shown | Configuration (ch. 07) |

Questions for the next workshop: how is the 30% upfront agreed (all big
customers or per deal)? Who decides what the workshop builds first?
Does the warranty need to be tracked in Odoo (repairs) or only the serial
number?

</details>

## 12. Self-check

1. Name the six phases of an implementation and one deliverable of each.
   <details><summary>Answer</summary>Discovery (requirements log), Design (fit-gap and solution design), Build (configured test database), Test (signed UAT report), Deploy (cutover plan / production database), Support (issue log, handover documents).</details>
2. What makes a requirement "good"?
   <details><summary>Answer</summary>It is specific and testable, has a priority and a source, and states the need rather than a solution.</details>
3. List the fit-gap categories from cheapest to most expensive.
   <details><summary>Answer</summary>Standard, configuration, automation, process change (cheap but needs change management), customization.</details>
4. Why give imported records an External ID?
   <details><summary>Answer</summary>So re-importing the file updates records instead of duplicating them, and so other import files can reference them.</details>
5. Why rehearse the data migration at least twice?
   <details><summary>Answer</summary>To find data and format problems before go-live, to let key users validate the results, and to know how long each step takes in the cutover window.</details>
6. What should happen to a production copy used for testing?
   <details><summary>Answer</summary>It should be neutralized so it cannot send emails, run scheduled jobs against real systems, or process payments.</details>
7. Give three go / no-go criteria.
   <details><summary>Answer</summary>Must UAT scenarios passed; migrated data validated by key users and the accountant; users trained with access tested; a fallback plan exists.</details>
8. Why keep customizations few?
   <details><summary>Answer</summary>Each one costs development and testing, and must be checked or rewritten at every yearly major upgrade.</details>

## Further practice

- Odoo eLearning (implementation and app courses): <https://www.odoo.com/slides>
- Official user documentation for each app: <https://www.odoo.com/documentation/master/applications.html>
- Then do the full [Capstone Project](11-capstone-project.md).
