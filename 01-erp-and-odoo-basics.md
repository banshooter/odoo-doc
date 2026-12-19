---
title: "01 - ERP and Odoo Basics"
---

# 01 - ERP and Odoo Basics

> Consultant Path, chapter 1 of 11. Next: [02 - Sales and CRM](02-sales-crm.md).
> Back to the [learning path](README.md).
>
> **Who this is for:** you have never worked with an ERP and you don't know
> business terms like "purchase order" or "journal entry". A little
> programming experience helps for later chapters but is not needed here.

## What you will learn

- What an ERP is and which problems it solves for a company.
- What an Odoo consultant does all day, and how this learning path gets you there.
- The business vocabulary used in every later chapter, with the Odoo name of each concept.
- The two business flows (selling and buying) that almost every requirement touches.
- How to run Odoo with demo data and walk through a full sale yourself.

## 1. What an Odoo consultant does

A company buys Odoo to run its business better. Someone has to understand
how that company works, decide how Odoo should be set up for it, set it up,
move its data in, train its people and support them after go-live. That
someone is the **Odoo consultant** (often called a *functional consultant*).

| Activity | Share of the job | Covered in |
| --- | --- | --- |
| Understanding the client's business and processes | High | 01, 09 |
| Knowing what each Odoo app does out of the box | High | 02 - 07 |
| Configuring Odoo without code (settings, access, automation, imports) | High | 08 |
| Running the project: workshops, fit-gap, data migration, testing, training, go-live | High | 09 |
| Writing precise specifications for developers when customization is unavoidable | Medium | 10 |
| Programming | Low (optional) | 10, reference docs |

The golden rule you will meet again and again: **standard first**. Adapt the
company's process to standard Odoo when reasonable, configure when needed,
and customize with code only when there is a real business reason. Every
customization costs money at each upgrade.

Throughout the path we follow one fictional client, **Maple Seating Co.**, a
small company that designs and sells office chairs ("Ergo Chair" in Black
and Grey, "Task Stool", and an hourly "Assembly service"). It buys
components from vendors, assembles chairs in its workshop, stores them in one
warehouse, and sells to businesses, in a showroom and online. In
[chapter 11](11-capstone-project.md) you implement Odoo for them from start to finish.

## 2. What is an ERP?

### The problem it solves

Picture a small company that sells office chairs.

- The **sales** person keeps customers and quotes in a spreadsheet.
- The **warehouse** keeps stock counts in another spreadsheet.
- The **buyer** orders chairs from the factory by email.
- The **accountant** types invoices into accounting software.

When a customer orders 10 chairs, someone has to copy the order to the
warehouse sheet, check stock, maybe email the factory, then tell the
accountant to invoice. Every copy is a chance for a mistake, and nobody sees
the whole picture.

An **ERP** (Enterprise Resource Planning) system replaces all of that with
**one application and one shared database**. The sales order the sales
person confirms *automatically* tells the warehouse what to ship, lowers the
stock when it ships, and lets the accountant create the invoice with one
click. Everyone works on the same records.

### Odoo in one paragraph

Odoo is an open-source ERP written in **Python** (server) and **JavaScript**
(browser UI), storing everything in **PostgreSQL**. It is split into
**apps** (Sales, Inventory, Accounting, Purchase, Manufacturing, HR,
Website, ...). Each app is a **module** you can install or not. Installing
two apps that work together (say Sales and Inventory) automatically connects
them.

## 3. The business vocabulary you need

You will see these words in the UI **and** in the code. The last column is
the name of the **model** (think: class / database table) that stores it.

### People and things

| Business word | Plain meaning | Odoo model |
| --- | --- | --- |
| Contact / Partner | Any person or company you deal with: customer, supplier, employee's address... Odoo puts them all in one table. | `res.partner` |
| Customer | A partner you sell to. | `res.partner` |
| Vendor / Supplier | A partner you buy from. | `res.partner` |
| Company | Your own business. One database can hold several (multi-company). | `res.company` |
| User | Someone who can log in to Odoo. Each user is linked to a partner. | `res.users` |
| Product | Something you sell or buy (a chair, an hour of consulting). | `product.template` |
| Product variant | A specific version of a product (chair, *red*, *size L*). | `product.product` |
| Unit of Measure (UoM) | Units, kg, hours, boxes of 12... | `uom.uom` |

### Selling (the "Sales" app)

| Business word | Plain meaning | Odoo model |
| --- | --- | --- |
| Lead / Opportunity | A *possible* customer who showed interest (CRM app). | `crm.lead` |
| Quotation | A price offer sent to a customer. Not binding yet. | `sale.order` (state *draft/sent*) |
| Sales Order (SO) | A quotation the customer accepted: now we must deliver. | `sale.order` (state *sale*) |
| Order line | One row of an order: product, quantity, price. | `sale.order.line` |

Notice: a quotation and a sales order are **the same record** at different
stages. This "one record, several states" pattern is everywhere in Odoo.

### Buying (the "Purchase" app)

| Business word | Plain meaning | Odoo model |
| --- | --- | --- |
| Request for Quotation (RFQ) | Asking a vendor for a price. | `purchase.order` (draft) |
| Purchase Order (PO) | A confirmed order to a vendor. | `purchase.order` (confirmed) |

### Stock (the "Inventory" app)

| Business word | Plain meaning | Odoo model |
| --- | --- | --- |
| Warehouse | A physical building with stock. | `stock.warehouse` |
| Location | A place where goods can be: a shelf, a whole warehouse, or a *virtual* place like "Customers" or "Vendors". | `stock.location` |
| Transfer / Picking | A document for moving goods: a **Receipt** (goods coming in), a **Delivery Order** (goods going out), or an internal move. | `stock.picking` |
| Stock move | One product moving from one location to another inside a transfer. | `stock.move` |
| On hand quantity / Quant | How many units of a product sit in a location right now. | `stock.quant` |
| Lot / Serial number | Tracks a batch (lot) or a single unit (serial number). | `stock.lot` |
| Route | Rules for how products get where they are needed (buy it, make it, ship in 2 steps...). | `stock.route` |

**Key idea:** in Odoo, stock is never just "edited". Goods **move** from one
location to another. A sale moves chairs from *WH/Stock* to the virtual
location *Customers*; a purchase moves them from *Vendors* to *WH/Stock*.
The quantity on hand is the result of all those moves.

### Money (the "Accounting / Invoicing" app)

| Business word | Plain meaning | Odoo model |
| --- | --- | --- |
| Invoice | The bill you send to a customer. | `account.move` (type *out_invoice*) |
| Vendor bill | The bill a vendor sends you. | `account.move` (type *in_invoice*) |
| Credit note | A "negative invoice" to refund or correct. | `account.move` |
| Payment | Money received or paid. | `account.payment` |
| Journal entry | The accounting record behind every invoice, bill and payment. | `account.move` |
| Journal | A "book" grouping entries of one kind: Sales, Purchases, Bank, Cash. | `account.journal` |
| Account / Chart of accounts | Categories money is recorded in (Bank, Receivables, Sales revenue...). The list of all of them is the chart of accounts. | `account.account` |
| Tax | VAT / sales tax rules. | `account.tax` |
| Localization | A module with a country's chart of accounts, taxes and legal reports. | `l10n_<country>` modules |

**Double-entry bookkeeping in 30 seconds:** every journal entry has lines
whose **debits equal credits**. When you invoice 100 to a customer, one line
says "the customer owes us 100" (Receivable, debit) and another says "we
earned 100" (Revenue, credit). You don't have to master this to start, but it
explains why Odoo refuses to save unbalanced entries and why so many models
end up creating an `account.move`.

### Other apps you will hear about

| App | What it does | Main model |
| --- | --- | --- |
| Manufacturing (MRP) | Build products from components using a recipe. | `mrp.production`, recipe = Bill of Materials `mrp.bom` |
| Project | Tasks and projects. | `project.task` |
| Employees (HR) | Employee records. | `hr.employee` |
| Point of Sale | Cash register for shops. | `pos.order` |
| Website / eCommerce | Public website and online shop built on the same data. | `website`, `sale.order` |

## 4. Two flows every Odoo consultant should know

Almost every client requirement fits into one of these two chains.

### Quote-to-cash (selling)

```
  Lead ──► Quotation ──► Sales Order ──► Delivery Order ──► Invoice ──► Payment
 crm.lead   sale.order    sale.order     stock.picking     account.move  account.payment
           (draft)        (confirmed)    (goods leave)     (posted)      (invoice paid)
```

1. A **lead** turns into an opportunity; you send a **quotation**.
2. The customer accepts; you **confirm** it -> it becomes a **sales order**.
3. Because Inventory is installed, confirming creates a **delivery order**.
4. The warehouse **validates** the delivery -> stock moves to *Customers*.
5. You **create the invoice** from the sales order and **post** it.
6. The customer pays; you **register the payment** -> invoice is *Paid*.

### Procure-to-pay (buying)

```
  RFQ ──► Purchase Order ──► Receipt ──► Vendor Bill ──► Payment
 purchase.order (draft → confirmed)  stock.picking  account.move  account.payment
```

Same idea in the other direction: order from a vendor, receive goods (stock
goes up), record their bill, pay it.

When a client describes a need, ask yourself: **where in these chains
does it happen, and which records does it touch?** That usually tells you
which app and which chapter of this path to look in.

## 5. Exercise: use Odoo like a user

You cannot advise a client on a flow you have never clicked through
yourself. Do this once; it takes about 20 minutes.

### Start Odoo with demo data

Follow [Run and Deploy, section 2](reference/DEPLOYMENT.md) to install PostgreSQL and
the Python dependencies, then:

```sh
./odoo-bin -d consult --with-demo -i sale_management,stock,account --dev=all
```

- `-d consult` creates a database called *consult*.
- `--with-demo` fills it with fake customers, products and orders.
- `-i ...` installs Sales, Inventory and Invoicing. Odoo also installs the
  bridge `sale_stock` automatically.

Open <http://localhost:8069> and log in with **admin / admin**.

### Walk through quote-to-cash

1. Open the **Sales** app, click **New**.
2. Pick any **Customer**, then in the order lines click **Add a product**,
   choose a product that is stored in stock (e.g. a desk or chair from
   the demo data), quantity 2.
3. Click **Confirm**. The quotation becomes a **Sales Order**. Notice the new
   **Delivery** button at the top (a "smart button").
4. Click **Delivery**. You are now in the Inventory app, on a
   **delivery order** going from *WH/Stock* to *Customers*. Click
   **Validate**.
5. Go back to the sales order (breadcrumbs at the top). Click
   **Create Invoice**, then **Create Draft**.
6. On the draft invoice, click **Confirm** (or **Post**). The accounting
   entry behind it (balanced debit/credit lines) is hidden by default in
   Community; [chapter 05](05-accounting.md) shows how to display the
   **Journal Items** tab with "Show Full Accounting Features".
7. Click **Pay**, then **Create Payment**. The invoice shows *Paid*.

You just created a `sale.order`, a `stock.picking` with `stock.move`s,
changed `stock.quant`s, and created two `account.move`s (invoice and
payment) and an `account.payment`.

### Turn on developer mode and look under the hood

Add `?debug=1` to the URL (e.g. `http://localhost:8069/odoo?debug=1`). A
bug icon appears in the top bar.

- Hover any field label: the tooltip shows the **technical field name** and
  the **model**.
- Bug icon -> **View Fields**, **Edit View: Form**: see the model's fields and
  the XML that draws the screen.
- **Settings -> Technical** menu: models, views, actions, menus,
  scheduled actions (cron jobs), all stored as records.

**Tip:** when someone describes a bug in business words ("the delivered
quantity is wrong on the order line"), developer mode is how you find the
technical name (`sale.order.line`, field `qty_delivered`) to search for in
the code.

## 6. Self-check

1. In one sentence, what is the main benefit of an ERP compared with separate spreadsheets?
   <details><summary>Answer</summary>All departments work on the same records in one shared database, so information is entered once and flows automatically from sales to warehouse to accounting.</details>
2. Are a quotation and a sales order two different records in Odoo?
   <details><summary>Answer</summary>No. It is the same <code>sale.order</code> record at different stages (states).</details>
3. A customer is a <code>res.partner</code>. What is a vendor?
   <details><summary>Answer</summary>Also a <code>res.partner</code>. Odoo keeps all contacts in one model.</details>
4. When the warehouse ships 2 chairs, how does Odoo record it?
   <details><summary>Answer</summary>As stock moves from the location WH/Stock to the virtual location Customers, grouped in a delivery order (<code>stock.picking</code>). Quantities on hand are the result of these moves.</details>
5. Name the steps of quote-to-cash in order.
   <details><summary>Answer</summary>Lead/opportunity, quotation, sales order, delivery, invoice, payment.</details>
6. Name the steps of procure-to-pay in order.
   <details><summary>Answer</summary>Request for quotation, purchase order, receipt, vendor bill, payment.</details>
7. What does "standard first" mean for a consultant?
   <details><summary>Answer</summary>Prefer standard Odoo features and configuration; customize with code only when there is a real business reason, because customizations cost money at every upgrade.</details>
