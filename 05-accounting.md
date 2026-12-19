---
title: "05 - Accounting and Invoicing"
---

# 05 - Accounting and Invoicing

> Consultant Path, chapter 5 of 11. Previous: [04 - Inventory](04-inventory.md). Next: [06 - Manufacturing](06-manufacturing.md). Back to the [learning path](README.md).

## What you will learn

- Enough accounting to talk to an accountant: assets, liabilities, equity, income, expenses, debit and credit, receivable and payable, accrual vs cash, fiscal year.
- How Odoo stores accounting: chart of accounts, journals, journal entries (`account.move`) and journal items (`account.move.line`).
- The full order-to-cash and procure-to-pay flows, and the exact journal entry each step creates.
- Invoices, credit notes, vendor bills, payments, reconciliation, taxes, fiscal positions, payment terms, multi-currency, lock dates, analytic accounting.
- What the Community **Invoicing** app (module `account`) really contains, and what is **Enterprise only**.

A word on editions. In this repository the module `account` installs an app called **Invoicing** (see `'name': 'Invoicing'` in `addons/account/__manifest__.py` and the root menu in `addons/account/views/account_menuitem.xml`). The full "Accounting" app - financial reports (Profit and Loss, Balance Sheet, General Ledger, Aged Receivable, tax return), the bank reconciliation widget, bank synchronization, statement file import, follow-ups, assets, budgets, consolidation, lock-date screen - is **Enterprise only** (modules such as `account_accountant` and `account_reports`, which are not in this repo). Always check which edition the client has before promising a feature.

## Accounting primer for non-accountants

### Why accounting exists

A company must be able to answer two questions at any time:

1. **What do we own and owe right now?** This snapshot is the **balance sheet**.
2. **Did we make or lose money over a period?** This movie is the **profit and loss statement** (P&L, also called income statement).

Accounting records every business event (a sale, a purchase, a payment) so that both questions can be answered, and so that tax authorities and auditors can check the numbers.

### The five families of accounts

An **account** is a named bucket that accumulates amounts, for example "Bank" or "Product Sales". Every account belongs to one of five families:

| Family | Plain meaning | Maple Seating example |
| --- | --- | --- |
| Assets | What the company owns or is owed | Cash in the bank, chairs in the warehouse, money customers still owe |
| Liabilities | What the company owes to others | Unpaid vendor bills, sales tax collected but not yet paid to the state, a bank loan |
| Equity | What belongs to the owners | Money the founders invested, profits kept in the company |
| Income (revenue) | Value earned by selling | Sales of Ergo Chairs, Assembly service hours |
| Expenses | Value consumed to run the business | Cost of the components in sold chairs, rent, salaries |

Assets, liabilities and equity are **balance sheet** accounts (they keep their balance year after year). Income and expenses are **P&L** accounts (they measure one period and are "closed" into equity at year end).

### The accounting equation

```
Assets = Liabilities + Equity
```

Everything the company owns was financed either by someone else (liabilities) or by the owners (equity). When the founders of Maple Seating put 50,000 into the bank, assets (bank) go up 50,000 and equity (capital) goes up 50,000. The equation still holds. Profit increases equity: if Maple Seating earns 1,000 more income than expenses, equity grows by 1,000. That is why the balance sheet always balances - every event changes both sides by the same amount, or moves value between two accounts on the same side.

### Debit and credit (double-entry bookkeeping)

Every event is recorded as a **journal entry** with at least two lines. Each line is either a **debit** (left column) or a **credit** (right column), and **total debits always equal total credits**. Forget the everyday meaning of the words; they are just "left" and "right".

| Family | A debit... | A credit... | Normal balance |
| --- | --- | --- | --- |
| Assets | increases | decreases | Debit |
| Expenses | increases | decreases | Debit |
| Liabilities | decreases | increases | Credit |
| Equity | decreases | increases | Credit |
| Income | decreases | increases | Credit |

Memory aid: assets and expenses live on the left (debit); liabilities, equity and income live on the right (credit).

Example - the founders invest 50,000:

| Account | Debit | Credit |
| --- | ---: | ---: |
| Bank (asset) | 50,000 | |
| Capital (equity) | | 50,000 |

A **T-account** is the accountant's sketch of one account: debits on the left, credits on the right. After buying 2,000 of components on credit and paying 1,500 of that bill, the Accounts Payable T-account looks like:

```
        Accounts Payable (liability)
   Debit               |   Credit
   --------------------+--------------------
   1,500 (payment)     |   2,000 (vendor bill)
   --------------------+--------------------
                       |     500 balance (still owed)
```

### Receivable and payable

- **Accounts Receivable** (an asset): money customers owe you. An invoice increases it; the customer's payment decreases it.
- **Accounts Payable** (a liability): money you owe vendors. A vendor bill increases it; your payment decreases it.

In Odoo, each customer and vendor has a receivable and a payable account (usually the same shared ones), and the system tracks the open amount per partner.

### Accrual vs cash basis

- **Accrual basis**: income is recorded when it is earned (when the invoice is issued), expenses when they are incurred (when the bill is received), whatever the payment date. This is what Odoo does by default and what most companies must do.
- **Cash basis**: income and expenses are recorded only when money moves. Some small companies or some taxes (for example, VAT on payment in some countries) use it. Odoo supports cash-basis taxes with the **Cash Basis** setting (`tax_exigibility`).

### Fiscal year and periods

A **fiscal year** is the 12-month period the company reports on (often January to December, but not always). At the end of each period, accountants **close**: they check balances, record adjustments, lock the period so nobody changes it, and report. At year end, the P&L result is transferred into equity ("retained earnings").

### Cost of goods sold and inventory

When Maple Seating buys components, they are an **asset** (inventory) as long as they sit in the warehouse. When a chair is sold, its cost becomes an **expense** called **Cost of Goods Sold** (COGS). Sale price minus COGS is the **gross margin**. Recording this movement automatically is called **perpetual inventory valuation**; computing it once per period from a stock count is **periodic valuation**.

## The business process

### Order-to-cash (selling an Ergo Chair to a business customer)

Assumptions: price 300, sales tax 15% (the generic chart's default tax), component cost 180, product category valued "Perpetual (at invoicing)". Account names come from Odoo's generic chart (`addons/account/data/template/account.account-generic_coa.csv`); your localization will use other numbers.

```
 Quotation --> Sales Order --> Delivery --> Customer Invoice --> Payment --> Bank matching
 (no entry)    (no entry)      (no entry*)  (entry 1 + 2)        (entry 3)   (Enterprise widget)
```

\* In 20.0, receipts and deliveries do not post journal entries for normal stock moves; the stock value is booked at invoicing (perpetual) or at period closing (periodic). See "Configuration that changes behavior".

Entry 1 - customer invoice (Sales journal):

| Account | Debit | Credit |
| --- | ---: | ---: |
| 1210 Accounts Receivable | 345 | |
| 4000 Product Sales | | 300 |
| 2510 Tax Received | | 45 |

Entry 2 - COGS lines added to the same invoice (only for storable products with perpetual valuation):

| Account | Debit | Credit |
| --- | ---: | ---: |
| 5000 Cost of Goods Sold | 180 | |
| 1101 Inventory Valuation | | 180 |

Entry 3 - customer payment (Bank journal), when the payment method has an outstanding account:

| Account | Debit | Credit |
| --- | ---: | ---: |
| Outstanding Receipts (or the bank account) | 345 | |
| 1210 Accounts Receivable | | 345 |

The payment's receivable line is then **reconciled** (matched) with the invoice's receivable line, and the invoice shows "Paid".

### Procure-to-pay (buying seat cushions)

```
 RFQ --> Purchase Order --> Receipt --> Vendor Bill --> Payment
 (no)    (no entry)         (no entry*) (entry 4)       (entry 5)
```

Entry 4 - vendor bill for 10 cushions at 18 + 15% tax. With perpetual valuation, the line goes to the stock account instead of an expense account:

| Account | Debit | Credit |
| --- | ---: | ---: |
| 1101 Inventory Valuation (or 6000 Expenses if not perpetual) | 180 | |
| 1310 Tax Paid | 27 | |
| 2110 Accounts Payable | | 207 |

Entry 5 - payment to the vendor:

| Account | Debit | Credit |
| --- | ---: | ---: |
| 2110 Accounts Payable | 207 | |
| Outstanding Payments (or the bank account) | | 207 |

Point of Sale (showroom) and eCommerce follow the same logic: a POS session posts its sales and payments when it is closed; an online order becomes a sales order, then an invoice (see chapters on those apps).

## Key concepts

| Concept | What it means | Where in Odoo (technical model) |
| --- | --- | --- |
| Fiscal localization | Country package: chart of accounts, taxes, fiscal positions, legal reports | `l10n_*` modules; Settings > Fiscal Localization (`chart_template`) |
| Chart of accounts | List of all accounts of the company | Configuration > Chart of Accounts (`account.account`, field `account_type`) |
| Journal | A "book" grouping entries of one kind: Sales, Purchase, Bank, Cash, Credit Card, Miscellaneous | Configuration > Journals (`account.journal`, field `type`) |
| Journal entry | One balanced business event. Invoices, bills, credit notes, payments' entries and manual entries are all this model | `account.move`, field `move_type` (`out_invoice`, `out_refund`, `in_invoice`, `in_refund`, `entry`, receipts) |
| Journal item | One debit or credit line of an entry | `account.move.line` (`debit`, `credit`, `balance`, `account_id`, `partner_id`) |
| Payment | Money received or sent | `account.payment` |
| Reconciliation | Matching debit and credit lines on the same receivable/payable account | `account.partial.reconcile`, `account.full.reconcile`, `matching_number` on lines |
| Bank statement | Transactions reported by the bank | `account.bank.statement`, `account.bank.statement.line` |
| Tax | Rate and accounts used to compute and record tax | Configuration > Taxes (`account.tax`), Tax Groups (`account.tax.group`) |
| Fiscal position | Rules that replace taxes and accounts for some customers (foreign, exempt) | Configuration > Fiscal Positions (`account.fiscal.position`) |
| Payment terms | When an invoice is due, with optional early payment discount | Configuration > Payment Terms (`account.payment.term`) |
| Currency | Foreign currencies and rates | Configuration > Currencies (`res.currency`, `res.currency.rate`) |
| Analytic accounting | Second dimension (project, department, channel) on top of accounts | `account.analytic.plan`, `account.analytic.account`, `analytic_distribution` on lines |

## Configuration that changes behavior

All paths below start from the **Invoicing** app. Settings is at Invoicing > Configuration > Settings.

**Prerequisite in Community: "Show Full Accounting Features".** Out of the box, the admin user only has the Invoicing "Administrator" right. Journal entries, journal items, the Chart of Accounts menu, the invoice "Journal Items" tab, the product category "Accounting" tab and the Analytics settings are restricted to the technical groups `account.group_account_readonly` / `account.group_account_user` ("Show Full Accounting Features"). To see them: activate developer mode, open Settings > Users & Companies > Users > your user, and in the Access Rights tab tick "Show Full Accounting Features" under "Extra Rights" (only shown in developer mode).

| Setting / field | Technical name | Effect |
| --- | --- | --- |
| Fiscal Localization (Package) | `chart_template` on `res.config.settings` | Loads the chart of accounts, taxes, fiscal positions and journals for the company's country. Read-only once entries exist - choose before posting anything. |
| Fiscal Country | `account_fiscal_country_id` | Domestic country used for tax reports and fiscal positions. |
| Default Taxes | `sale_tax_id`, `purchase_tax_id` | Taxes put on new products. |
| Prices (Default Sales Price Include) | `account_price_include` ("Tax Included" / "Tax Excluded") | Whether sales prices include tax by default. Override per tax with "Included in Price" (`price_include_override`). |
| Rounding Method | `tax_calculation_rounding_method` | Round tax per line or globally; small differences on big invoices. |
| Cash Basis | `tax_exigibility` | Taxes "Based on Payment" are moved to the final tax account only when paid. |
| Main Currency / Currencies | `currency_id`, `base.group_multi_currency` | Multi-currency turns on automatically when a second currency is activated. |
| Automatic Currency Rates | `module_currency_rate_live` | Upgrade toggle (Enterprise module). In Community, enter rates manually on the currency. |
| Exchange difference entries | `currency_exchange_journal_id`, `income_currency_exchange_account_id`, `expense_currency_exchange_account_id` | Where realized gains/losses are booked (journal "Exchange Difference", code EXCH). |
| Total Rounding | `group_cash_rounding` | Round invoice totals to the smallest coin (`account.cash.rounding`). |
| Sales Credit Limit | `account_use_credit_limit` | Warn when a customer exceeds their limit. |
| Invoice Online Payment | `module_account_payment` | Customers pay invoices from the portal with a payment provider. |
| PEPPOL Invoicing | `module_account_peppol` | Send/receive e-invoices over Peppol (shown for eligible countries). |
| Analytic Accounting | `group_analytic_accounting` (Analytics block, needs full accounting features) | Shows analytic distribution on lines and the Analytic Accounting menus. |
| Early payment discounts | `account_journal_early_pay_discount_gain_account_id` / `..._loss_account_id` | Accounts used when a customer pays within the discount period. |
| Restricted Audit Trail | `restrictive_audit_trail` | Logs every change to posted entries; mandatory in some countries. |
| Customer Payment Terms / Fiscal Position on partner | `property_payment_term_id`, `property_account_position_id` | Contact > Sales & Purchase tab (Payment Terms) and "Fiscal Information" group. |
| Payment account on a bank journal's payment method | `payment_account_id` on `account.payment.method.line` (journal form, Incoming / Outgoing Payments tabs) | If empty (the default in most localizations), "Pay" records and matches the payment but posts no journal entry. Set "Outstanding Receipts/Payments" or the bank account itself to post one. |
| Product category valuation | `property_valuation` ("Periodic (at closing)" default / "Perpetual (at invoicing)"), `property_cost_method` (Standard Price, AVCO, FIFO) | Category form > Accounting tab (Invoicing > Configuration > Invoicing > Product Categories). Perpetual: bills debit the stock account and invoices add COGS lines. Periodic: a "Stock Closing" entry is posted from the inventory valuation at closing. |
| Fiscal year end | `fiscalyear_last_day`, `fiscalyear_last_month` on `res.company` | Set through the "Set Periods" onboarding step. |
| Lock dates | `fiscalyear_lock_date`, `tax_lock_date`, `sale_lock_date`, `purchase_lock_date`, `hard_lock_date` on `res.company` | Enforced by `account`, but this repo has no screen to set them; the Lock Dates screen comes with Enterprise. |

Multi-currency mechanics: an invoice in EUR stores `amount_currency` in EUR and `debit`/`credit` in company currency at the invoice-date rate. If the rate changed by payment date, reconciliation creates an exchange difference entry in the EXCH journal (Foreign Exchange Gain / Loss).

### Menus and reports you will find in Community

| Menu (Invoicing app) | Content |
| --- | --- |
| Dashboard | One card per journal: invoices to validate, bills, bank balance, "Transactions" (bank statements list) |
| Customers | Invoices, Credit Notes, Payments, Products, Customers |
| Vendors | Bills, Refunds, Payments, Products, Vendors |
| Accounting > Transactions | Journal Entries, Analytic Items (full accounting features / analytic only) |
| Review > Control | Journal Items, Audit Trail |
| Reporting > Management | Invoice Analysis (`account.invoice.report`), Cashflow Analysis (bank and cash statement lines), Analytic Report |
| Configuration | Settings, Chart of Accounts, Taxes, Journals, Currencies, Fiscal Positions, Multi-Ledger, Payment Terms, Product Categories, Analytic Accounting |

PDF documents in Community: invoice PDF, payment receipt, bank statement. The Reporting menu also defines empty folders "Statement Reports", "Partner Reports" and "Taxes & Fiscal"; they are filled by Enterprise (`account_reports`): Balance Sheet, Profit and Loss, General Ledger, Trial Balance, Partner Ledger, Aged Receivable/Payable, tax return (Enterprise only). A useful Community substitute: Review > Control > Journal Items, pivot view, rows = Account, measure = Balance, filtered on a date range.

### Bank, closing, analytic and e-invoicing in practice

- **Bank statements.** Community stores statements (`account.bank.statement`) and the bank journal card shows the balance. Importing statement files (CSV, OFX, CAMT, QIF - the QIF setting is an upgrade toggle), bank synchronization and the reconciliation widget that matches statement lines with invoices are Enterprise only. Community users register payments with **Pay**, match them through the outstanding credits widget, and can flag a payment with the **Mark as Reconciled** action once they see it on the bank statement.
- **Period closing (basics).** Check that all bills and invoices of the period are posted, payments are matched, and stock valuation is right (periodic valuation: post the "Stock Closing" entry). Then lock the period and declare taxes. Community has no closing wizard and no lock-date screen; posted entries can be secured with an inalterable hash (Accounting > Closing > Secure Entries, visible in developer mode).
- **Analytic accounting.** An analytic plan (`account.analytic.plan`, for example "Channel" or "Project") contains analytic accounts (`account.analytic.account`). Each invoice or bill line carries an `analytic_distribution` (for example 100% "Showroom", or 50/50 between two projects). Plans can be Optional, Mandatory or Unavailable per document type. Analytic Distribution Models fill the distribution automatically by partner, product or account. Analytic Items (`account.analytic.line`) are what the Analytic Report groups.
- **E-invoicing.** `account_edi_ubl_cii` is auto-installed with `account` and produces structured XML invoices (Peppol BIS 3, XRechnung, ZUGFeRD, Factur-X, NLCIUS, A-NZ, SG); the format is chosen per contact (`invoice_edi_format`). `account_peppol` auto-installs for companies in Peppol countries and sends/receives documents through the Peppol network after registration. Many countries add their own e-invoicing module (`l10n_*_edi*`).
- **Debit notes.** `account_debit_note` (Community) adds debit notes to charge a customer more on an existing invoice.

## Typical client requirements and how to meet them

| # | Requirement (client words) | Standard answer | Customization? |
| --- | --- | --- | --- |
| 1 | "We are a US company and need the correct taxes and accounts." | Set the company country before installing Invoicing; the matching `l10n_*` package (here `l10n_us_account`) is installed and its chart loaded. Review taxes with the accountant. | No |
| 2 | "Export customers outside the country pay no sales tax." | Fiscal position "Foreign Trade" with Detect Automatically (`auto_apply`), and a 0% tax whose "Replaces" field (`original_tax_ids`) lists the domestic tax. | No |
| 3 | "Some customers (schools) are tax-exempt." | Create a fiscal position "Tax Exempt" and set it on those contacts (Fiscal Information). Store the exemption certificate as an attachment. | No |
| 4 | "Big accounts get 2% off if they pay within 7 days, otherwise net 30." | Payment term "2/7 Net 30" ships with `account`; it uses Early Discount (`early_discount`, `discount_percentage`, `discount_days`). | No |
| 5 | "We invoice German customers in EUR." | Activate EUR, set the pricelist/invoice currency; exchange differences are automatic. Rates: manual in Community, automatic with `currency_rate_live` (Enterprise). | No |
| 6 | "We need margin by sales channel: B2B, showroom, web." | Analytic plan "Channel" with three analytic accounts; analytic distribution models to fill them automatically. Reporting via Invoicing > Reporting > Analytic Report (full accounting features). | Maybe (automatic rules per channel) |
| 7 | "Our accountant wants a P&L and balance sheet every month." | Enterprise only (`account_reports`). In Community: Journal Items pivot grouped by account, or export to the accountant's software. | Yes in Community, or buy Enterprise |
| 8 | "Import our bank statements and match them to invoices." | Statement import (CSV/OFX/CAMT/QIF), bank sync and the reconciliation widget are Enterprise only. In Community: register payments with "Pay" and use the outstanding credits widget on invoices. | Enterprise or custom import |
| 9 | "Send e-invoices to public-sector customers." | `account_edi_ubl_cii` (auto-installed) generates UBL/CII files (Peppol BIS 3, XRechnung, Factur-X...) chosen per contact (`invoice_edi_format`); `account_peppol` sends them on Peppol in eligible countries. | No (country rules vary) |
| 10 | "Stock value must be visible in accounting in real time." | Set product categories to "Perpetual (at invoicing)" with a stock valuation account; cost method AVCO or FIFO for chairs. | No |

## Hands-on exercises

Create a demo database with sales, purchase and stock (stock_account, sale_stock and purchase_stock install automatically):

```
./odoo-bin -d consult --with-demo -i account,sale_management,purchase,stock
```

Before starting, rename the company to "Maple Seating Co." (Settings > Users & Companies > Companies) and give your admin user "Show Full Accounting Features" as described above. Create products "Ergo Chair" (storable, variants Black/Grey, sales price 300, cost 180), "Task Stool" and "Assembly service" (service, unit Hours).

### Exercise 1 - Explore the localization and chart of accounts

1. Invoicing > Configuration > Settings: read the Fiscal Localization package and Fiscal Country.
2. Invoicing > Configuration > Chart of Accounts: filter on type Receivable, then Payable, then Income.
3. Invoicing > Configuration > Journals: open Sales, Purchases, Bank, Miscellaneous Operations.

Expected result: you can name the receivable, payable, sales and stock valuation accounts of the company and the type of each journal (Sales, Purchase, Bank, Miscellaneous).

### Exercise 2 - Invoice and its journal entry

1. Invoicing > Customers > Invoices > New. Customer: a demo company, renamed "Brightdesk Offices". Line: 2 x Ergo Chair (Black).
2. Look at the totals and tax, then click **Confirm**.
3. Open the **Journal Items** tab.

Expected result: the invoice is Posted with a number; the Journal Items tab shows a receivable debit equal to the total, a sales credit of 600 and a tax credit. Debits equal credits.

### Exercise 3 - Payment and reconciliation

1. On the invoice of exercise 2, click **Pay**, keep the Bank journal, click **Create Payment**.
2. Note the payment status ribbon. Then open Invoicing > Configuration > Journals > Bank > Incoming Payments tab and look at the payment method's account column.
3. Create a second invoice for the same customer, then create a customer payment from Invoicing > Customers > Payments > New for a larger amount and confirm it. Open the second invoice: under the totals, an "Outstanding credits" list proposes the payment; click **Add**.

Expected result: both invoices show "Paid". You can explain why the first payment created no journal entry if the payment method account is empty, and what changes once it is filled.

### Exercise 4 - Credit note

1. On a paid or unpaid invoice, click **Credit Note**, give a reason ("1 chair damaged"), click **Reverse**.
2. Edit the credit note to 1 chair, confirm it.
3. On the original invoice (if unpaid), use the outstanding credits widget to apply it.

Expected result: a document of type Customer Credit Note (`out_refund`) whose journal entry mirrors the invoice (receivable credited, sales debited); the invoice residual decreases by one chair plus tax.

### Exercise 5 - Vendor bill from a purchase order

1. Purchase > New: vendor "Cushion Supply", 10 seat cushions at 18. **Confirm Order**, then **Receive** and validate the receipt.
2. Invoicing > Vendors > Bills > New: same vendor; use the **Auto-Complete** field to select the purchase order. Set a bill date and **Confirm**.

Expected result: the bill lines come from the PO; the purchase order's "Vendor Bills" smart button shows 1. In Journal Items, the payable is credited with the total incl. tax.

### Exercise 6 - Fiscal position for an export customer

1. Create contact "Nordic Workspace AS" with a country outside the company's country.
2. Create an invoice for 1 Task Stool and look at the Fiscal Position (Other Info tab) and the taxes.
3. Invoicing > Configuration > Fiscal Positions: open the automatically applied one and the taxes linked to it.

Expected result: the export fiscal position is picked automatically and the domestic tax is replaced (or removed) according to its rules.

### Exercise 7 - Perpetual valuation and COGS

1. Invoicing > Configuration > Invoicing > Product Categories: open the Ergo Chair category, Accounting tab, set Valuation to "Perpetual (at invoicing)" and Cost Method to "Average Cost (AVCO)".
2. Sell and deliver 1 Ergo Chair from Sales, then **Create Invoice** > **Create Draft**, and confirm it.
3. Check the invoice's Journal Items.

Expected result: besides receivable, sales and tax lines, the invoice contains a COGS debit and a stock valuation credit equal to the chair's cost.

## Questions clients ask

**Is Odoo Invoicing enough, or do we need Enterprise Accounting?**
Invoicing covers invoices, bills, payments, taxes, multi-currency and analytic tags. If the company wants its accountant to close books, produce statutory reports and reconcile the bank inside Odoo, it needs Enterprise. Many small companies use Community and send exports to an external accountant.

**Can I delete a posted invoice?**
No. Reset it to draft (if not locked or hashed) or, better, issue a credit note. Auditors require the numbering sequence to have no unexplained gaps.

**Why does the invoice say "Paid" when the money is not yet on the bank?**
In Community, registering a payment marks the invoice paid immediately. With Enterprise Accounting an "In Payment" status appears until the bank transaction is matched.

**Can we have different invoice numbering for showroom and B2B?**
Yes, create another Sales journal with its own short code; the number sequence follows the journal.

**How do we handle a customer paying less because of bank fees?**
In the payment wizard, when the amount is lower, choose to mark the invoice as fully paid and book the difference to an expense account (write-off).

**Can we change the chart of accounts later?**
You can add and rename accounts at any time. Switching to another localization package is blocked once entries exist (the field becomes read-only).

**Do we need to type exchange rates?**
In Community, yes (Configuration > Currencies > rates). Automatic rates need `currency_rate_live` (Enterprise).

**Where is our profit?**
In Community, approximate it with Invoicing > Reporting > Invoice Analysis or a Journal Items pivot grouped by account type. The official P&L report is Enterprise only.

## Common mistakes

| Mistake | Consequence | Prevention |
| --- | --- | --- |
| Installing Invoicing before setting the company country | Generic chart loaded instead of the national one | Set country (and state for US) first, check Fiscal Localization before any entry |
| Testing on the production database with real numbering | Gaps and test invoices in the legal sequence | Use a duplicate/test database |
| Creating a new tax instead of a fiscal position for exempt customers | Salespeople pick the wrong tax by hand | Use fiscal positions, auto-applied where possible |
| Expecting P&L, Balance Sheet or bank reconciliation in Community | Disappointed client late in the project | Confirm edition and reporting needs in the first workshop |
| Product categories left on default accounts and valuation | COGS and stock value wrong or missing | Review category Accounting tab with the accountant |
| Editing posted entries instead of reversing them | Audit trail problems, tax already declared changes | Use credit notes and reversal entries |
| Forgetting to define the fiscal year end | Wrong period boundaries in reports | Complete the "Set Periods" step |
| Mixing B2B tax-included and tax-excluded prices | Wrong totals | Decide `account_price_include` and use pricelists consistently |

## Self-check

1. Name the five families of accounts and their normal balance (debit or credit).
<details><summary>Answer</summary>
Assets (debit), expenses (debit), liabilities (credit), equity (credit), income (credit).
</details>

2. Why does the balance sheet always balance?
<details><summary>Answer</summary>
Every journal entry has equal debits and credits, so Assets = Liabilities + Equity stays true; profit (income minus expenses) ends up in equity.
</details>

3. Which model stores an invoice, a vendor bill and a manual journal entry?
<details><summary>Answer</summary>
All three are `account.move`, distinguished by `move_type`; their lines are `account.move.line`.
</details>

4. What entry does a 300 + 15% tax customer invoice create?
<details><summary>Answer</summary>
Debit Accounts Receivable 345, credit Product Sales 300, credit Tax Received 45 (plus COGS lines if perpetual valuation applies).
</details>

5. What does reconciliation mean in Odoo?
<details><summary>Answer</summary>
Matching debit and credit journal items on a reconcilable account (receivable/payable/outstanding) so the open amount becomes zero, e.g. an invoice with its payment. Records: `account.partial.reconcile` and `account.full.reconcile`.
</details>

6. A customer in another country should not be charged domestic tax. Which tool do you use?
<details><summary>Answer</summary>
A fiscal position (`account.fiscal.position`), ideally with Detect Automatically, replacing the domestic tax with an export/0% tax.
</details>

7. Which of these are Enterprise only: Invoice Analysis, Balance Sheet, bank reconciliation widget, credit notes, follow-up reminders?
<details><summary>Answer</summary>
Balance Sheet, the bank reconciliation widget and follow-ups are Enterprise. Invoice Analysis and credit notes are in Community.
</details>

8. In 20.0, when does a storable product's cost hit COGS with perpetual valuation?
<details><summary>Answer</summary>
When the customer invoice is posted ("Perpetual (at invoicing)"): COGS lines debit Cost of Goods Sold and credit the stock valuation account.
</details>

9. Why do we use lock dates?
<details><summary>Answer</summary>
To prevent changes to periods already closed or declared to tax authorities. In this repo they are fields on the company; the screen to set them is Enterprise.
</details>

10. What is the difference between accrual and cash basis?
<details><summary>Answer</summary>
Accrual records income/expenses when invoiced/billed; cash basis when paid. Odoo is accrual by default; cash-basis taxes use the Cash Basis setting.
</details>

## Further practice

- Repeat the order-to-cash flow for the "Assembly service" (3 hours) and compare its journal entry with a chair invoice: no COGS lines for a service.
- Add a vendor bill in EUR, change the EUR rate, pay it, and find the exchange difference entry in the Exchange Difference journal.
- Create an analytic plan "Channel" with accounts B2B, Showroom, Web, and an analytic distribution model applying "Web" to one customer. Check the Analytic Items.
- Read the technical code behind what you clicked: `addons/account/models/account_move.py` (invoices), `account_payment.py` (payments), `account_tax.py` (taxes).
- Official documentation: https://www.odoo.com/documentation/master/applications.html (Finance section) and the free courses on https://www.odoo.com/slides (Odoo eLearning).

> **Important:** a consultant implementing accounting does not replace the client's accountant. Validate the chart of accounts, taxes, fiscal positions, valuation method and opening balances with the accountant, and remember that legal and tax rules (invoice mentions, e-invoicing mandates, tax rates, retention periods) are country-specific and change over time.
