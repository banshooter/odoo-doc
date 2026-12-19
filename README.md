---
title: "Odoo Consultant Learning Path"
---

# Odoo Consultant Learning Path

A step-by-step path from **"I have never used an ERP"** to **"I can run a
small Odoo implementation as a junior consultant"**. It is written for
people with no business-software background and only a little programming
experience, using the Odoo Community code in this repository (version 20.0).

> **Be realistic:** these documents give you the knowledge and a structured
> practice plan. Becoming a confident consultant also takes practice on
> real projects, ideally next to an experienced consultant, and many
> consultants also take Odoo's official certification. See the end of
> [chapter 11](11-capstone-project.md).

## How the path works

- **One fictional client all the way:** *Maple Seating Co.*, a small company
  that designs, assembles and sells office chairs. Every chapter uses it,
  and the capstone project implements Odoo for it from start to finish.
- **Learn, then do:** each chapter explains the business first, then Odoo,
  then gives hands-on exercises with expected results, common mistakes, and
  a self-check with answers.
- **Standard first:** you learn to meet requirements with standard features
  and configuration before thinking about code.

## The path

| Stage | Chapter | You will be able to... | Time |
| --- | --- | --- | --- |
| **1. Foundations** | [01 - ERP and Odoo Basics](01-erp-and-odoo-basics.md) | Explain what an ERP and a consultant do, use the business vocabulary, run Odoo and click through a full sale | 2-3 days |
| **2. The apps** | [02 - Sales and CRM](02-sales-crm.md) | Configure the pipeline, quotations, pricelists, invoicing policies | 3-4 days |
| | [03 - Purchase](03-purchase.md) | Configure vendors, RFQs, approvals, bill control | 2-3 days |
| | [04 - Inventory](04-inventory.md) | Design warehouses, routes, replenishment, traceability and valuation | 5-7 days |
| | [05 - Accounting and Invoicing](05-accounting.md) | Understand accounting basics and configure invoicing, taxes, payments | 5-7 days |
| | [06 - Manufacturing](06-manufacturing.md) | Set up bills of materials, work centers and manufacturing orders | 3-4 days |
| | [07 - Other Apps](07-other-apps.md) | Position Project, Timesheets, HR, Expenses, Website, eCommerce, POS | 4-5 days |
| **3. Consultant skills** | [08 - Configuration Toolkit](08-configuration-toolkit.md) | Meet requirements without code: access, imports, automation, reports | 3-4 days |
| | [09 - Implementation Methodology](09-implementation-methodology.md) | Run workshops, fit-gap, data migration, tests, training, go-live | 3-4 days |
| | [10 - Technical Primer for Consultants](10-technical-primer.md) | Read the data model, use the shell, specify a customization | 3-4 days |
| **4. Prove it** | [11 - Capstone Project](11-capstone-project.md) | Implement Odoo for Maple Seating from discovery to go-live | 3-6 weeks |

Times assume part-time study. Total: roughly **2 to 4 months**.

Recommended order: 01 -> 02 -> 03 -> 04 -> 05 (the core flows build on each
other), then 06 and 07 in any order, then 08 -> 09 -> 10 -> 11.

## Before you start

You need a computer where you can run Odoo locally (macOS, Linux, or
Windows with WSL). Follow section 2 of the
[Run and Deploy Guide](reference/DEPLOYMENT.md) once; after that, every
chapter tells you which command to run to get a practice database with demo
data, for example:

```sh
./odoo-bin -d consult --with-demo -i sale_management,stock,account --dev=all
```

Then open <http://localhost:8069> and log in with **admin / admin**.

Tip: keep one practice database per chapter (`-d consult_sales`,
`-d consult_stock`, ...) so you can always start again from a clean state.
Drop old ones with `./odoo-bin db drop <name>`.

## Progress checklist

Copy this list and tick it as you go:

- [ ] 01 - Clicked through quote-to-cash and found the technical names in developer mode
- [ ] 02 - Completed the Sales and CRM exercises and self-check
- [ ] 03 - Completed the Purchase exercises and self-check
- [ ] 04 - Completed the Inventory exercises and self-check
- [ ] 05 - Completed the Accounting exercises and self-check
- [ ] 06 - Completed the Manufacturing exercises and self-check
- [ ] 07 - Completed the Other Apps exercises and self-check
- [ ] 08 - Built automation rules, imported data, configured access without code
- [ ] 09 - Wrote a requirements log and fit-gap for the Maple Seating workshop notes
- [ ] 10 - Installed the example module and wrote a specification
- [ ] 11 - Delivered all capstone stages and scored at least 3 on the rubric

## Technical reference (optional, for developers)

These documents are for readers who also want to develop on Odoo. A
consultant can skip them, or read them after chapter 10.

| Document | Content |
| --- | --- |
| [Architecture Overview](reference/ARCHITECTURE.md) | How the server, HTTP layer, ORM, modules and web client fit together |
| [Developer Guidelines](reference/DEVELOPER_GUIDELINES.md) | Coding rules, stable-branch policy, security, tests, git workflow |
| [Run and Deploy Guide](reference/DEPLOYMENT.md) | Local setup, production deployment, backups, deploying only some apps |
| [Example module](examples/equipment_loan/) | The Equipment Loan module built in chapter 10 |

Every document exists as Markdown (`.md`) and as standalone HTML (`.html`).

## Where else to learn

- Odoo official user documentation: <https://www.odoo.com/documentation/master/applications.html>
- Odoo eLearning (free courses per app, certification preparation): <https://www.odoo.com/slides>
- The house rules for code contributions in `skills/` at the repository root.
