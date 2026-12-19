---
title: "02 - Sales and CRM"
---

# 02 - Sales and CRM

> Consultant Path, chapter 2 of 11. Previous: [01 - ERP and Odoo Basics](01-erp-and-odoo-basics.md). Next: [03 - Purchase](03-purchase.md). Back to the [learning path](README.md).

## What you will learn

- How a company turns a first contact into cash, and which Odoo app covers each step (CRM, Sales, Invoicing).
- The difference between a lead, an opportunity, a quotation and a sales order, and how they are linked.
- Which settings really change the sales process (pricelists, discounts, online signature and payment, invoicing policy, quotation templates) and when to switch them on.
- How to answer typical client requirements with standard configuration, and how to spot the ones that need customization.
- How sales connects to the other apps: Inventory (deliveries), Invoicing (taxes, payment terms, invoices) and Project/Timesheets (services).

## The business process

Maple Seating Co. sells Ergo Chairs, Task Stools and hours of Assembly service. A typical B2B sale looks like this:

1. **Someone shows interest.** A facility manager fills the contact form on the website, or a salesperson meets her at a trade fair. At this point Maple Seating does not know if she is a serious buyer. This raw, unqualified contact is a **lead**.
2. **The salesperson qualifies it.** He calls back, checks the budget and the need (40 chairs for a new office). The lead becomes an **opportunity**: a potential deal with an expected revenue and a probability of winning.
3. **The salesperson sends a quotation.** A quotation (also called a "quote") is a priced offer: products, quantities, prices, taxes, validity date and conditions. It can be negotiated and revised.
4. **The customer accepts.** She signs online, maybe pays a deposit. The quotation is **confirmed** and becomes a **sales order**: a commitment from both sides.
5. **Maple Seating delivers.** The warehouse ships the chairs (delivery order, see the Inventory chapter); the technician performs the assembly hours.
6. **Maple Seating invoices and gets paid.** An invoice is issued, either for what was ordered or for what was actually delivered, and the payment is registered (see the Accounting chapter).

```
  CRM app                          Sales app                       Other apps
 +--------+  qualify  +-------------+  send   +-----------+  confirm  +-------------+
 |  Lead  | --------> | Opportunity | ------> | Quotation | --------> | Sales order |
 +--------+           +-------------+         +-----------+           +-------------+
     |                   |      |                 ^   |                  |       |
     | (mark lost)    won|      |lost             |   | (customer signs/ |       |
     v                   v      v                 |   |  pays online)    |       |
  archived         pipeline  lost reason      revised |                  v       v
                   "Won"     recorded                 v            +----------+ +---------+
                                               expired/cancelled   | Delivery | | Invoice |
                                                                   | (stock)  | | (acct)  |
                                                                   +----------+ +---------+
                                                                                     |
                                                                                     v
                                                                                  Payment
```

Not every company uses every step. A shop that sells from a catalog may skip CRM entirely and create quotations directly; Maple Seating's showroom (Point of Sale) and webshop (eCommerce) skip quotations too - they are covered in later chapters.

## Key concepts

| Concept | What it means | Where in Odoo (technical model name) |
| --- | --- | --- |
| Lead | An unqualified contact or request. Only exists if the "Leads" setting is on. | CRM > Leads (`crm.lead` with `type = 'lead'`) |
| Opportunity | A qualified potential deal with expected revenue, probability and expected closing date. | CRM > Sales > My Pipeline (`crm.lead` with `type = 'opportunity'`) |
| Stage | A column of the pipeline Kanban (New, Qualified, Proposition, Won by default). A stage flagged "Is Won Stage?" marks the deal as won. | CRM > Configuration > Stages (`crm.stage`) |
| Lost reason | Why a deal was lost ("Too expensive", "Not enough stock"...). Used for analysis. | CRM > Configuration > Lost Reasons (`crm.lost.reason`) |
| Activity | A planned follow-up task (call, email, meeting, to-do) with a due date and an owner. | Clock icon on any record (`mail.activity`) |
| Sales team | A group of salespeople with a leader, its own pipeline and targets. | Sales > Configuration > Teams (`crm.team`) |
| Quotation / Sales order | The same record in two states: Quotation, Quotation Sent, Sales Order, Cancelled. | Sales > Orders > Quotations / Orders (`sale.order`) |
| Order line | One product, quantity, price, discount and taxes on an order. | Inside the order (`sale.order.line`) |
| Quotation template | A reusable model of quotation (lines, optional sections, validity, signature/payment rules). | Sales > Configuration > Sales Orders > Templates (`sale.order.template`) |
| Product / variant | A product template (Ergo Chair) and its variants (Ergo Chair Black, Ergo Chair Grey) built from attributes. | Sales > Products > Products (`product.template`, `product.product`) |
| Pricelist | A set of price rules (discount, surcharge, fixed price) per product, category, quantity or date. | Sales > Products > Pricelists (`product.pricelist`, `product.pricelist.item`) |
| Payment terms | When the customer must pay (immediately, 30 days, 30% now and the rest in 60 days...). | Invoicing > Configuration > Invoicing > Payment Terms (`account.payment.term`) |
| Tax | A rate applied on order lines (for example 20% VAT), computed and reported by accounting. | Invoicing > Configuration > Accounting > Taxes (`account.tax`) |
| Invoicing policy | Per product: invoice "Ordered quantities" or "Delivered quantities". | Product form, Sales tab (`product.template.invoice_policy`) |
| Down payment | An invoice for part of the order (percentage or fixed amount) before the final invoice. | "Create Invoice" wizard (`sale.advance.payment.inv`) |
| Loyalty / promotion program | Automatic discounts, coupons, discount codes, gift cards, loyalty points. | Sales > Promotions (`loyalty.program`) |
| Sales analysis | Pivot and graph reporting on order lines. | Sales > Reporting (`sale.report`) |

Note: the Sales app you install is the module `sale_management`. It adds quotation templates and the Sales menu on top of the base module `sale`, which other apps (eCommerce, Point of Sale) also use.

## Configuration that changes behavior

Most settings live in **Settings > Sales** (or **Sales > Configuration > Settings**) and **Settings > CRM**. Some are feature toggles that give users access to extra fields (technical: a security group, `implied_group`), others install a module (`module_*`), others store a company value.

### CRM settings

| Setting (UI label) | What it changes in the process | Enable when | Technical name |
| --- | --- | --- | --- |
| Leads | Adds the Leads menu and a qualification step: new requests arrive as leads and must be converted to opportunities. Without it, everything is an opportunity directly in the pipeline. | Many low-quality incoming requests (web forms, emails) that someone screens before salespeople see them. | `group_use_lead` -> `crm.group_use_lead` |
| Recurring Revenues | Adds recurring revenue and recurring plans (monthly, yearly) on opportunities. | Subscription or maintenance contracts. | `group_use_recurring_revenues` |
| Multi Teams | Lets one salesperson belong to several sales teams. | Salespeople split between, e.g., "Resellers" and "Direct" teams. | `is_membership_multi` (parameter `sales_team.membership_multi`) |
| Predictive Lead Scoring | Odoo computes a win probability from past won/lost deals on chosen fields. | Enough history (hundreds of closed deals). | `predictive_lead_scoring_*` |
| Rule-based Assignment | Automatically distributes leads to team members according to rules and capacity. | Several salespeople and steady lead flow. | `crm_use_auto_assignment` |
| Lead Enrichment / Lead Mining / Visits to Leads | Use paid Odoo IAP credits to enrich or generate leads. | Marketing-driven companies willing to pay for credits. | `module_crm_iap_enrich`, `module_crm_iap_mine`, `module_website_crm_iap_reveal` |

Per sales team (CRM > Configuration > Sales Teams), the checkboxes **Leads** and **Pipeline** (`use_leads`, `use_opportunities`) and an **email alias** (an address like `sales@...` that creates leads from incoming emails) also shape the flow. Per stage, **Days to rot** (`rotting_threshold_days`) highlights opportunities left untouched for too long - a recent addition worth showing to sales managers.

### Sales settings

| Setting (UI label) | What it changes | Enable when | Technical name |
| --- | --- | --- | --- |
| Variants | Products can have attributes (Color: Black/Grey) generating variants. | Same product in several colors, sizes... | `group_product_variant` |
| Variant Grid Entry | Enter quantities for many variants in a grid. | Large orders mixing variants. | `module_sale_product_matrix` |
| Units of Measure & Packagings | Sell in other units (hours, boxes of 4). | Selling by the hour or by pack. | `group_uom` |
| Discounts | Adds the "Disc.%" column on order lines and the "Discount" button for global discounts; also makes pricelist discounts visible to the customer instead of silently lowering the price. | Salespeople negotiate discounts. | `group_discount_per_so_line` -> `sale.group_discount_per_so_line` |
| Promotions, Coupons, Gift Card & Loyalty Program | Installs loyalty programs (and `sale_loyalty` automatically). | Promotions, coupon codes, loyalty points. | `module_loyalty` |
| Pricelists | Several price lists per customer, quantity, date or currency. | Different prices for resellers, volume discounts, foreign currencies. | `group_product_pricelist` |
| Online Signature | Customers sign the quotation in the portal to confirm it. Default per company, overridable per template and per order. | B2B deals needing a written agreement. | `portal_confirmation_sign` (company) / `require_signature` (order) |
| Online Payment (with "Payment" percentage) | Customers pay all or part of the quote online to confirm it. | Deposits or prepaid orders. | `portal_confirmation_pay`, `prepayment_percent` |
| Default Quotation Validity | Number of days before a quote expires (0 = never). | Prices change often (component costs). | `quotation_validity_days` |
| Sale Warnings | Show a warning or blocking message when selling a given product or to a given customer. | Bad payers, discontinued items. | `group_warning_sale` |
| Lock Confirmed Sales | Confirmed orders are locked and cannot be edited without "Unlock". | Strict control after confirmation. | `group_auto_done_setting` |
| Pro Forma Invoice | Adds "Send PRO FORMA Invoice" (a quote formatted as an invoice, for customs or prepayment). | International customers. | `group_proforma_sales` |
| Invoicing Policy | Company default for new products: "Ordered quantities" or "Delivered quantities". | Choose according to how the company bills (see below). | `sale_invoice_policy` (company), `invoice_policy` (product) |
| Automatic Invoice | Creates the invoice automatically when an online payment confirms the order. Only visible with "Ordered quantities" and online payment. | Prepaid web-like B2B flows. | `sale_automatic_invoice` |
| Services & Materials | Fixed-price and cost-based services and materials for re-invoicing. | Re-invoicing costs to customers. | `group_services_and_material` |
| Delivery Methods | Shipping methods and carrier integrations on orders. | Shipping costs billed to customers. | `module_delivery` |
| Mandatory Product | Prevents order lines without a product. | Clean reporting is required. | `sale_order_mandatory_product` |

There is no setting to enable quotation templates in 20.0: once the Sales app (`sale_management`) is installed, the **Template** field is on every quotation and the menu Sales > Configuration > Sales Orders > Templates is available.

### Product-level options seen from Sales

On the product form, the **Sales** tab holds the **Invoicing Policy**, **Optional Products** (suggested when the product is added to an order), and sales warnings. Note a 20.0 behavior: the invoicing policy is recomputed when you change the **Product Type**, and choosing "Goods" sets it back to "Ordered quantities". Set the product type first, then the policy.

Taxes: each product has default **Sales Taxes** (`taxes_id`); they are copied to the order line **Taxes** column (`tax_ids`) and can be replaced by a **fiscal position** (rules that map taxes, e.g. "EU customer -> 0% intra-community"). Taxes are configured by the accountant; as a sales consultant you only check that each product and customer gets the right ones.

Payment terms: set on the customer (**Sales & Purchase** tab > **Payment Terms**, `property_payment_term_id`) and copied to the order and then to the invoice. They define due dates and optional early payment discounts (`early_discount`).

## Typical client requirements and how to meet them

| # | Maple Seating says... | Standard Odoo answer | Customization? |
| --- | --- | --- | --- |
| 1 | "We give 10% to resellers on all chairs." | Enable Pricelists and Discounts. Create a "Resellers" pricelist with a rule on the product category Chairs, "Apply" = Discount, 10%. Set it as **Pricelist** on reseller contacts (Sales & Purchase tab). With Discounts on, the customer sees list price and "10%" on the line. | No |
| 2 | "Above 20 chairs, the price drops to 180 per chair." | Pricelist rule with **Min. Quantity** 20 and "Apply" = Fixed Price, 180 (`min_quantity`, `compute_price = 'fixed'`). | No |
| 3 | "We invoice 30% upfront, the rest after delivery." | Either the "Create Invoice" wizard with "Down payment (percentage)" 30%, then a "Regular invoice" later (the down payment is deducted automatically); or Online Payment with Payment 30% so the customer pays the deposit when accepting the quote. Payment terms with 30%/70% installments are a third option if one invoice is enough. | No |
| 4 | "Customers must sign before we start production." | Enable Online Signature (company default) or tick it on a quotation template. The quote is confirmed when the customer clicks "Accept & Sign" in the portal. | No |
| 5 | "Every office quote has the same structure: chairs, then optional armrests and assembly." | Quotation template with lines and an optional section. The customer can add optional lines himself from the online quote. | No |
| 6 | "We only invoice what we have shipped." | Set **Invoicing Policy = Delivered quantities** on goods (requires Inventory, `sale_stock`). "Create Invoice" then only invoices delivered quantities; partial deliveries give partial invoices. | No |
| 7 | "Assembly is billed per hour actually worked." | Service product with unit "Hours", invoicing policy "Based on Timesheets" (`service_policy = 'delivered_timesheet'`, from `sale_timesheet`), creating a task in a project. Technicians log timesheets; invoices follow the hours. | No |
| 8 | "Spring promotion: buy 4 Task Stools, get 1 free." | Sales > Promotions > Discount & Loyalty: program type "Buy X Get Y". The salesperson adds the reward on the quotation with the **Reward** button (codes go through **Coupon Code**). | No |
| 9 | "Salespeople must not give more than 15% discount without approval." | No standard approval on discounts in Community. Options: training plus reporting on discounts, or a custom constraint/approval step. | Yes (small development or Enterprise approval tools) |
| 10 | "We want sales commissions per salesperson." | The "Commissions" setting (`module_sale_commission`) installs an app that is not in this repository. | Enterprise only, or customization |

## Hands-on exercises

Create a fresh database with demo data. From the repository root:

```bash
./odoo-bin -d consult --with-demo -i crm,sale_management,sale_stock,sale_loyalty,sale_timesheet,payment_demo
```

`sale_crm` installs automatically (it bridges `sale` and `crm`). Log in as `admin` / `admin`. `payment_demo` adds a fake payment provider named "Demo" so you can test online payments.

### Exercise 1 - From lead to quotation

1. Go to **Settings > CRM** and enable **Leads**. Save.
2. **CRM > Leads > New**: "40 chairs for new office", company "Northwind Offices", email and phone of your choice. Save.
3. Click **Convert to Opportunity**, create a new customer. Set **Expected Revenue** 9000 and an **Expected Closing** date.
4. Open the activity (clock) icon, schedule a "Call" for tomorrow.
5. In **CRM > Sales > My Pipeline**, drag the card to "Qualified", then to "Proposition".
6. Open the opportunity and click **New Quotation**.

Expected result: a quotation in state "Quotation" linked to the opportunity (the "Quotations" smart button on the opportunity shows 1). Your scheduled call appears in **CRM > Sales > My Activities**.

### Exercise 2 - Ergo Chair with variants, sold with a reseller pricelist

1. **Settings > Sales**: enable **Variants**, **Pricelists** and **Discounts**. Save.
2. **Sales > Products > Products > New**: "Ergo Chair", Sales Price 220. In **Attributes & Variants** add attribute "Color" (create it if missing) with values Black and Grey. Save: two variants exist.
3. **Sales > Products > Pricelists > New**: "Resellers". Add a rule: apply on product "Ergo Chair", Discount 10%.
4. Open customer "Northwind Offices", tab **Sales & Purchase**, set Pricelist "Resellers".
5. Create a quotation for this customer with 10 Ergo Chair Grey.

Expected result: the line shows unit price 220 and 10% in the discount column, subtotal 1980 before taxes. Remove the Discounts setting and try again: the unit price is directly 198 and no discount is shown.

### Exercise 3 - Quotation template with optional products, signature and deposit

1. **Settings > Sales**: enable **Online Signature** and **Online Payment**, Payment 30%.
2. **Sales > Configuration > Sales Orders > Templates**: open the demo template "Office Furniture" to see how it is built, then create "Office Setup": 1 line Ergo Chair Black, then a section "Options" marked optional containing a Task Stool and an Assembly service line. Quotation Duration: 15 days.
3. Create a quotation for "Northwind Offices", choose **Template** "Office Setup".
4. Click **Preview** to open the customer view of the quote.

Expected result: the expiration date is today + 15 days, the optional lines can be added or removed by the customer in the portal, and the button reads "Sign & Pay" (signature then 30% payment). Pay with the "Demo" provider: the order becomes a "Sales Order" and the payment is linked to it.

### Exercise 4 - Invoicing policy and down payment

1. Open product "Task Stool": product type Goods, tick **Track Inventory**, then set **Invoicing Policy** to "Delivered quantities" (in this order - see the note above).
2. Create and confirm a sales order for 10 Task Stools. A **Delivery** smart button appears (from `sale_stock`).
3. Click **Create Invoice**, choose "Down payment (percentage)", 30%. Post the invoice.
4. Open the delivery, deliver only 6 (validate and create a backorder).
5. Back on the order, click **Create Invoice** > "Regular invoice".

Expected result: the second invoice bills 6 stools and deducts the 30% down payment. The order's "Delivered" column shows 6, "Invoiced" 6, and the remaining 4 will be invoiced after the backorder is delivered.

### Exercise 5 - Lost reason, promotion and reporting

1. Create a second opportunity, then click **Lost** and choose "Too expensive".
2. **Sales > Promotions > Discount & Loyalty > New**: type "Buy X Get Y", rule 4 Task Stool, reward 1 free Task Stool.
3. Create a quotation with 4 Task Stools and click **Reward** on the order to claim the free stool.
4. Open **Sales > Reporting > Sales**, switch to pivot, group rows by Salesperson and columns by Product Category.
5. Open **CRM > Reporting > Pipeline**, filter on lost opportunities, group by Lost Reason.

Expected result: a reward line with a negative amount equal to the price of one stool appears on the quotation; the sales pivot shows revenue per salesperson; the CRM report counts your lost deal under "Too expensive".

## Questions clients ask

**Do we need CRM if we already use Sales?**
No. CRM is useful when you need to follow deals before a price is given (pipeline, probabilities, follow-ups). If customers order directly, the Sales app alone is enough. They work together through `sale_crm` when both are installed.

**What is the difference between a quotation and a sales order?**
It is the same document (`sale.order`) at different stages. Before confirmation it is a quotation and changes nothing elsewhere. After **Confirm**, it becomes a sales order: deliveries are created, quantities are reserved and it can be invoiced.

**Can a customer accept a quote without calling us?**
Yes. Click **Send**: the email contains a link to the customer portal where he can view, sign ("Accept & Sign") and/or pay ("Accept & Pay"), depending on the signature and payment settings of the order.

**Can we have different prices for the same chair?**
Yes, with pricelists: by customer, by quantity, by date range or by currency. The customer's pricelist is chosen automatically on the order and can be changed per order.

**Will taxes be correct for foreign customers?**
Taxes come from the product and are adapted by the customer's fiscal position. The accountant sets these up; test one quote per customer type (domestic, EU, export) during the project.

**Can we invoice before delivering?**
Yes: products with "Ordered quantities" can be invoiced right after confirmation; with "Delivered quantities", use a down payment if you want money before shipping.

**Can we see what each salesperson sold this month?**
Yes: Sales > Reporting > Salespersons (pivot and graph on `sale.report`), and CRM > Reporting > Pipeline / Forecast for open deals.

**What happens to a quote that the customer never answers?**
It expires on its expiration date (from the validity days or the template's Quotation Duration); the customer can no longer accept it online. You can duplicate it or change the date to re-offer.

## Common mistakes

| Mistake | Consequence | Avoid it by |
| --- | --- | --- |
| Enabling Leads for a small team that gets few requests | Extra conversion step nobody needs; leads pile up unconverted. | Start with opportunities only; enable Leads when a qualification step really exists. |
| Setting the invoicing policy before the product type | Policy silently reset to "Ordered quantities" when the type changes to Goods; customers billed before delivery. | Choose the product type first, then review the Sales tab. |
| Typing discounts by hand on every line instead of pricelists | Inconsistent prices, no control, no reporting on agreed conditions. | Encode agreed conditions in pricelists; keep manual discounts for exceptions. |
| Forgetting to assign the pricelist / payment terms on the customer | Reseller gets public price; invoices due immediately. | Include pricelist and payment terms in the customer import file. |
| Confirming orders to "test" in production | Real deliveries and reservations are created. | Test in a duplicate database; cancel test orders immediately. |
| Using CRM stages to represent delivery or invoicing steps | Pipeline becomes a mix of sales and operations; won/lost stats are wrong. | Pipeline stops at "Won"; delivery and invoicing status are on the sales order. |
| Not recording a lost reason | No way to learn why deals are lost. | Keep the lost reasons list short and meaningful. |
| Activating online payment without a configured payment provider | Customers cannot confirm the quote. | Configure a provider in Sales > Configuration > Payments before going live. |

## Self-check

1. What is the technical difference between a lead and an opportunity?
<details><summary>Answer</summary>
Both are `crm.lead` records; the field `type` is 'lead' or 'opportunity'. Leads only exist when the "Leads" setting (group `crm.group_use_lead`) is enabled.
</details>

2. A quotation is confirmed. Which model holds it now, and what changes?
<details><summary>Answer</summary>
Still `sale.order`, its state goes from Quotation (or Quotation Sent) to Sales Order. If Inventory is installed, a delivery order is created for goods; the order can now be invoiced according to the invoicing policy.
</details>

3. Maple Seating wants resellers to see "220, discount 10%" rather than "198" on their quotes. What do you configure?
<details><summary>Answer</summary>
A pricelist with a 10% discount rule assigned to resellers, plus the Discounts setting (`sale.group_discount_per_so_line`), which makes pricelist discounts appear in the discount column.
</details>

4. Which setting would you use for "the customer must pay 30% to confirm the quote online"?
<details><summary>Answer</summary>
Online Payment with Payment set to 30% (`portal_confirmation_pay`, `prepayment_percent`), plus a payment provider. It can be overridden per quotation template ("Prepayment") and per order.
</details>

5. A product has invoicing policy "Delivered quantities". 10 are ordered, 6 delivered. What does "Create Invoice" > "Regular invoice" bill?
<details><summary>Answer</summary>
6 units (minus any down payment already invoiced). The remaining 4 are invoiced once delivered.
</details>

6. Where do quotation templates come from, and how do you enable them in 20.0?
<details><summary>Answer</summary>
From the `sale_management` module (the Sales app). There is no setting: the Template field and Sales > Configuration > Sales Orders > Templates are available as soon as the app is installed.
</details>

7. Which bridge module creates a delivery when a sales order is confirmed, and which one bills hours from timesheets?
<details><summary>Answer</summary>
`sale_stock` (auto-installed with Sales and Inventory) for deliveries; `sale_timesheet` (with `sale_project`) for the "Based on Timesheets" service invoicing policy.
</details>

8. A client asks for an approval workflow when discounts exceed 15%. Standard or custom?
<details><summary>Answer</summary>
Not standard in Community. It needs a customization (or Enterprise tools); meanwhile pricelists and sales reporting reduce the risk.
</details>

## Further practice

- Official user documentation, Sales and CRM sections: https://www.odoo.com/documentation/master/applications.html
- Free Odoo eLearning courses on CRM and Sales: https://www.odoo.com/slides
- Redo exercise 3 with the "Office Furniture" demo template and compare it with yours: which lines are optional, what validity, signature and prepayment it uses.
- Build a second sales team "Resellers" with its own pipeline and email alias, and check that its opportunities are kept separate in CRM > Sales > Teams.
- Sell 10 hours of "Assembly service" with "Based on Timesheets", log 6 hours on the generated task, and check what "Create Invoice" proposes.
