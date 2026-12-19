---
title: "11 - Capstone Project"
---

# 11 - Capstone Project: Implement Odoo for Maple Seating Co.

> Consultant Path, chapter 11 of 11. Previous: [10 - Technical Primer for Consultants](10-technical-primer.md).
> Back to the [learning path](README.md).

## What you will do

You run a complete (simulated) Odoo implementation for Maple Seating Co.,
from discovery to go-live, on a **fresh database without demo data**. It is
the closest thing to a real first project, and the best proof that you can
work as a junior Odoo consultant.

Plan **3 to 6 weeks** part-time. Work through the stages in order; each one
ends with deliverables you can show (to a mentor, a future employer, or
yourself).

```
 Stage 1     Stage 2      Stage 3        Stage 4       Stage 5      Stage 6
 Discovery → Design    →  Build       →  Data       →  Test &    →  Go-live &
 brief       fit-gap      configure      migration     train        review
```

## 1. The client brief

> **Maple Seating Co.** designs, assembles and sells office chairs. 18
> employees. One company in your own country, using your country's
> currency and taxes, plus a small retail showroom.
>
> **Products**
> - *Ergo Chair* - colors Black and Grey. Sold at 349 (Black) and 369
>   (Grey). Tracked by serial number (5-year warranty). Assembled in-house.
> - *Task Stool* - one model, 129. Assembled in-house, no serial number.
> - *Assembly service* - 60 per hour, sold for on-site installation at
>   business customers; installers record their hours.
> - Components bought from vendors: seat (black, grey), backrest (black,
>   grey), wheel (sold by vendors in boxes of 50, used one by one), frame,
>   gas lift, stool seat, stool base.
>
> **Selling**
> - B2B: about 30 quotations a week, sent by email, signed online.
>   Resellers get 10% off. Customers with orders above 10,000 pay a 30%
>   down payment. Standard payment term: 30 days.
> - Showroom: walk-in customers pay by card or cash.
> - Website: catalog with online payment; shows whether a chair is in stock.
>
> **Buying**
> - Two vendors for wheels: *RollFast* (cheaper, 10-day lead time) and
>   *QuickWheel* (more expensive, 3 days). Prefer RollFast.
> - Purchases above 5,000 must be approved by the managing director.
> - Wheels are reordered automatically below 200 units, up to 1,000.
>
> **Warehouse and workshop**
> - One warehouse. Deliveries go through a packing area before shipping.
> - Chairs are assembled when stock runs low or for big orders (make to
>   order for orders of 20+ is fine as a manual decision).
> - Assembly of an Ergo Chair takes 25 minutes on the "Assembly Bench".
>
> **Accounting**
> - Invoices sent by email; the accountant wants stock valued in the
>   accounts (perpetual valuation) at average cost.
>   (In Odoo 20.0 terms: "Perpetual (at invoicing)" with the Average Cost
>   method - see [chapter 04](04-inventory.md) and [chapter 05](05-accounting.md).)
> - Installers' travel expenses are reimbursed and, when made for a
>   customer project, re-invoiced to the customer.
>
> **People and access**
> - Sales team (3 people) must not see purchase prices or accounting.
> - Warehouse staff (4) only use Inventory and Manufacturing.
> - The accountant sees everything in accounting but cannot confirm sales orders.
>
> **Reporting**
> - Monday: sales per salesperson and per product last week.
> - Month-end: stock valuation, open receivables.

Some requirements are deliberately vague or conflicting, as in real life.
Part of the exercise is to notice them and ask questions.

## 2. Stage 1 - Discovery

Tasks:

1. Draw the **as-is** process maps for: B2B quote-to-cash, showroom sale,
   web sale, procure-to-pay for components, assembly, expense
   reimbursement.
2. Write the **requirements log** (expect 30-50 lines), with MoSCoW priorities.
3. List **open questions** for the client (at least 10). Examples: Does the
   30% down payment apply automatically above 10,000 or per deal? Who can
   approve purchases when the managing director is away? Do showroom
   customers need invoices?

Deliverables: process maps, requirements log, open questions list.

Reference: [chapter 09](09-implementation-methodology.md), sections 2 and 11.

## 3. Stage 2 - Design

Tasks:

1. **Fit-gap** every requirement (standard / configuration / automation /
   process change / customization / out of scope) with the Odoo feature
   that meets it, using chapters 02 to 08.
2. Write the **solution design document**: one section per process with
   the to-be flow in Odoo and the configuration decisions.
3. Identify **at least one real gap** and write a full **specification**
   for it using the template in [chapter 10](10-technical-primer.md),
   section 6. (If you cannot find one, use: "showroom staff lend demo
   chairs to business customers for a one-week trial and must know where
   each demo chair is".)
4. Make a simple **project plan** with phases, durations and owners.

Deliverables: fit-gap table, solution design, one specification, plan.

## 4. Stage 3 - Build

Create a clean database for the project (no demo data):

```sh
./odoo-bin -d maple --without-demo \
    -i crm,sale_management,purchase,stock,mrp,account,point_of_sale,website_sale,hr_timesheet,sale_timesheet,hr_expense
```

Configure, keeping a **configuration log** (setting, value, reason, requirement ID):

| Area | What to set up | Chapter |
| --- | --- | --- |
| Company | Name, address, logo, currency, fiscal localization, document layout | 05, 08 |
| Users and access | 3 salespeople, 4 warehouse users, 1 accountant, 1 managing director, installers; access per the brief | 08 |
| Products | Categories, units of measure (wheel stocked per unit; a "Box of 50" unit used on the vendor price lines), variants for Ergo Chair, serial tracking, prices | 02, 03, 04 |
| Sales | Pricelist for resellers, payment terms, online signature, quotation template | 02 |
| Purchase | Vendors, vendor prices and lead times, approval threshold | 03 |
| Inventory | Delivery in 2 steps (pick + ship, or pack as you decide), reordering rule for wheels, valuation settings | 04 |
| Manufacturing | Work center, bills of materials for each chair variant and the stool, operations with durations | 06 |
| Accounting | "Show Full Accounting Features" for the accountant, taxes, journals, payment terms, product category valuation (Perpetual, Average Cost) and stock accounts, with the accountant's input | 04, 05 |
| Point of Sale | Showroom shop, payment methods card and cash | 07 |
| Website | Publish products, payment provider (test mode), stock display | 07 |
| Services | Assembly service product invoiced on timesheets, project for installations | 07 |
| Expenses | Expense categories, re-invoicing to customers | 07 |
| Automation | e.g. activity for the sales manager when a big order is confirmed; Monday report as a favorite | 08 |

If you wrote a specification for a customization, either build it yourself
using the module pattern in [chapter 10](10-technical-primer.md), or
describe how you would test it once a developer delivers it.

Deliverables: configured database, configuration log.

## 5. Stage 4 - Data migration

Create the import files (CSV or Excel) and import them **in order**, with
External IDs:

| File | Minimum content |
| --- | --- |
| 1. Contacts | 10 business customers (2 of them resellers), 4 vendors, contacts persons for 3 customers |
| 2. Products | All products and components with prices, units, categories, tracking |
| 3. Vendor prices | Wheels from both vendors with prices (per box of 50), minimum quantities, lead times |
| 4. Bills of materials | Ergo Chair Black, Ergo Chair Grey, Task Stool |
| 5. Opening stock | Components and finished chairs, with serial numbers for Ergo Chairs |
| 6. Open sales orders | 3 confirmed, not yet delivered orders |
| 7. Open invoices | 4 unpaid customer invoices, 2 unpaid vendor bills |

Then **rehearse**: duplicate the database before importing
(`./odoo-bin db duplicate maple maple_rehearsal`), import everything into
the copy, check totals, fix the files, and repeat until a full import runs
cleanly. Time it.

Deliverables: import files, import procedure with timings, validation checklist.

Reference: [chapter 08](08-configuration-toolkit.md) (import) and [chapter 09](09-implementation-methodology.md), section 5.

## 6. Stage 5 - Test and train

Tasks:

1. Write **at least 8 end-to-end test scenarios** (template in chapter 09,
   section 6.2) covering:
   - B2B order with reseller price, online signature, down payment, partial delivery and final invoice;
   - showroom sale and session closing;
   - web order paid online;
   - stock falls below the wheel minimum: RFQ created for RollFast, approval above 5,000;
   - big order with make-to-order assembly, serial numbers assigned;
   - installer timesheets invoiced to the customer;
   - travel expense re-invoiced;
   - month-end: stock value (Inventory > Reporting > Stock) and open receivables checked.
2. Run them as each user role (log in as a salesperson, a warehouse user,
   the accountant) and record results in an **issue log**. Fix and retest.
3. Write **two role-based user guides** (e.g. "Salesperson: from quotation
   to invoice", "Warehouse: receive and assemble"), 1-2 pages each with
   screenshots.

Deliverables: test scenarios with results, issue log, two user guides.

## 7. Stage 6 - Go-live and review

Tasks:

1. Write the **cutover plan** and **go / no-go checklist** for Maple
   Seating (template in chapter 09, section 8).
2. Simulate the cutover: take the rehearsal database, perform the final
   imports following your plan, have a "key user" (a friend or yourself)
   validate samples.
3. Write a one-page **project review**: what went well, what you would do
   differently, the improvement backlog for a phase 2, and the
   customizations to re-check at the next Odoo upgrade.

Deliverables: cutover plan, go / no-go checklist, project review.

## 8. Self-assessment rubric

Rate each area from 1 (not yet) to 4 (confident). Aim for at least 3 everywhere.

| Area | 1 - Not yet | 4 - Confident |
| --- | --- | --- |
| Business understanding | Cannot explain the client's processes | Explains each flow and its pain points in business terms |
| App knowledge | Unsure which app or feature fits | Maps every requirement to a feature without searching |
| Configuration | Changes settings by trial and error | Knows the effect of each setting before changing it |
| Access and security | Gives everyone admin rights | Each role sees exactly what the brief asks, tested by logging in as them |
| Data migration | Imports create duplicates or errors | Clean, repeatable, timed import with External IDs |
| Testing | Tests single screens | End-to-end scenarios per role, issues tracked to closure |
| Communication | Unclear requirements and decisions | Clear requirements log, fit-gap, specification, user guides |
| Standard-first mindset | Proposes code for every wish | Customizes only with a business case and an upgrade cost estimate |

## 9. After the capstone: becoming a consultant

- **Certification:** Odoo S.A. offers an official certification exam per
  major version. Check the eLearning platform (<https://www.odoo.com/slides>)
  for the current program and preparation courses.
- **Enterprise features:** many clients use Odoo Enterprise (Studio,
  full accounting reports, bank synchronization, Helpdesk, Field Service,
  Planning...). Get access to a trial and repeat parts of the capstone with
  them.
- **Specialize:** most consultants become strong in one or two areas first
  (for example accounting and localization, or supply chain and
  manufacturing), then broaden.
- **Shadow real projects:** join workshops and go-lives with an experienced
  consultant; nothing replaces real clients.
- **Keep your capstone deliverables:** they make a strong portfolio.
