---
title: "07 - Other Apps"
---

# 07 - Other Apps: Services, People, Website and Retail

> Consultant Path, chapter 7 of 11. Previous: [06 - Manufacturing](06-manufacturing.md). Next: [08 - Configuration Toolkit](08-configuration-toolkit.md). Back to the [learning path](README.md).

The previous chapters covered the "core loop" of a trading and manufacturing company: Sales, Purchase, Inventory, Accounting and Manufacturing. Most real projects also touch a ring of other apps around that loop: services billed by the hour, HR processes, the website and webshop, the shop counter, and marketing. This chapter gives you an overview of each one - enough to explain it to a customer, recognise its technical models, and know which setting to look at first. It does not go deep; you will learn the details on real projects.

All menu paths and field labels below were checked against the Odoo 20.0 Community source code. Where a click path depends on your configuration, it is described in general terms.

## What you will learn

- How Project, Timesheets and Sales work together to sell the "Assembly service" by the hour and invoice the hours actually worked.
- The HR family: Employees, Time Off, Expenses (including re-invoicing an expense to a customer), Attendances and Recruitment.
- Why every business document has a "chatter", and what activities, followers and email aliases are.
- How an online order on the Website becomes a `sale.order`, a payment transaction and a delivery.
- How the Point of Sale works with sessions and payment methods, and what it writes into Inventory and Accounting.
- What Email Marketing, Events, Surveys and Dashboards do, in one paragraph each.
- Which apps your customers may ask about that are only in Odoo Enterprise.

### Install the modules for the exercises

Run this once to create a practice database with demo data (demo data = sample records Odoo ships for testing) and every module used in this chapter:

```bash
./odoo-bin -d consult --with-demo -i sale_timesheet,hr_expense,hr_holidays,hr_attendance,hr_recruitment,website_sale,payment_demo,point_of_sale,pos_restaurant,mass_mailing,website_event,survey,spreadsheet_dashboard
```

Several "bridge" modules (small modules that connect two apps) install automatically when both of their parents are present, for example `sale_project`, `sale_expense`, `website_sale_stock` and `pos_stock`. You do not need to list them. If you also installed `stock` and `sale_management` in earlier chapters (recommended, use the same database), the Inventory links described below will work.

---

## 1. Project, Timesheets and selling services

### Purpose

Maple Seating does not only sell chairs; it sells installation work by the hour. The company needs to (1) organise the work as tasks, (2) let installers record the hours they spend, and (3) invoice the customer for exactly those hours. Three modules cooperate:

- **Project** (`project`) - organises work into projects and tasks shown on a kanban board (a board of cards in columns, one column per stage).
- **Timesheets** (`hr_timesheet`) - lets employees log time against a project or task.
- **Sales bridges** (`sale_project`, `sale_timesheet`) - a sold service product can create a task automatically, and the hours logged on that task become the "delivered quantity" on the sales order line, ready to invoice.

### Key concepts

| Concept | Technical model | What it is |
|---|---|---|
| Project | `project.project` | A container of tasks, e.g. "Customer installations". Has options such as Billable (`allow_billable`), Timesheets (`allow_timesheets`), Milestones, Task Dependencies, Recurring Tasks. |
| Task | `project.task` | One piece of work. When created from a sale, its "Sales Order Item" field (`sale_line_id`) links it to the order line. |
| Task stage | `project.task.type` | The kanban columns (New, In Progress, Done...). |
| Milestone | `project.milestone` | A checkpoint in a project; can also be an invoicing basis. |
| Timesheet line | `account.analytic.line` | One time entry: date, employee, project, task, description, hours (`unit_amount`). Yes, a timesheet is an analytic line - this is why time cost shows up in analytic (cost-tracking) reports. |
| Service product | `product.template` with type Service | Its "Create on Order" field (`service_tracking`) decides what the sale creates: Nothing, Task, Project & Task, or Project. Its "Invoicing Policy" (`service_policy`) can be Prepaid/Fixed Price, Based on Timesheets, Based on Milestones (if milestones are enabled) or Based on Delivery (Manual). |

The magic of `sale_timesheet`: a sales order line whose product is invoiced "Based on Timesheets" gets its delivered quantity computed from the timesheet lines linked to it (technically `qty_delivered_method = 'timesheet'`). "Create Invoice" on the order then invoices those hours.

### Settings that matter

- **Project > Configuration > Settings**: "Task Logs" (this installs `hr_timesheet`) and "Project Stages".
- **Timesheets > Configuration** (Settings page of the Timesheets app): "Project Time Unit" and "Encoding Method" (hours or days), reminders, and "Time Off" (creates timesheets automatically for approved leave, module `project_timesheet_holidays`).
- **On each project** (project form, settings tab): Billable, Timesheets, Milestones, Task Dependencies, Recurring Tasks. In 20.0 these are per-project options, not global settings.
- **On the employee**: "Hourly Cost" (`hourly_cost`) - used to value timesheets in cost and margin reports (Project > Reporting > Margins comes from `sale_project`).

### Maple Seating scenario

Maple Seating creates a service product "Assembly service": Product Type = Service, Sales Price 60.00 per hour, Unit = Hours, Invoicing Policy = Based on Timesheets, Create on Order = Task, with the project "Customer installations" selected. The customer Acme Offices orders 10 Ergo Chairs plus 4 hours of Assembly service. When the salesperson confirms the quotation, Odoo creates a task "S000xx - Assembly service" in "Customer installations", linked to the order line. The installer Jane logs 3.5 hours on the task. Back on the sales order, the Assembly line shows Delivered = 3.5, so the invoice bills 3.5 hours, not the 4 ordered.

### Exercise

1. In Sales, create the "Assembly service" product as described above (create the project "Customer installations" from the product form if needed, and make sure it is Billable with Timesheets enabled).
2. Create and confirm a quotation for any customer with 4 Hours of "Assembly service".
3. Use the "Tasks" smart button (the counter buttons at the top of a form) on the order to open the task; on its Timesheets tab, log 3.5 hours for an employee.
4. Return to the order and click "Create Invoice".

**Expected result:** one task created on confirmation; the order line shows Delivered 3.5 and Invoiced 0 before invoicing; the draft invoice contains 3.5 hours at 60.00 = 210.00 (before tax). Timesheets > Reporting > Timesheets > By Billing Type shows the 3.5 hours as billed on timesheets.

### Pitfall

Setting Invoicing Policy to "Prepaid/Fixed Price" when the customer should pay for time actually spent (or the reverse). The policy is copied to the order line when the quotation is created; changing the product later does not fix orders already confirmed. Also, a timesheet logged on a task that has no Sales Order Item is non-billable - check that installers log time on the task created by the sale, not on a random internal task.

---

## 2. People: Employees, Time Off, Expenses, Attendances, Recruitment

### Purpose

These apps manage the staff side of Maple Seating: who works there, when they are absent, what they spend, when they clock in, and who is being hired. All of them are built around one central record, the employee.

- **Employees** (`hr`) - the employee directory, departments, managers, working schedules.
- **Time Off** (`hr_holidays`) - leave requests, allocations (how many days someone is entitled to) and approvals.
- **Expenses** (`hr_expense`) - employees record what they paid (travel, meals), managers approve, accounting reimburses. With `sale_expense`, an expense can be re-invoiced to a customer.
- **Attendances** (`hr_attendance`) - check-in / check-out, from the backend or a kiosk screen.
- **Recruitment** (`hr_recruitment`) - job positions and an applicant pipeline.

### Key concepts

| Concept | Technical model | What it is |
|---|---|---|
| Employee | `hr.employee` | The person as a worker: job, department, manager, working schedule, private info. Distinct from a user (`res.users`, a login) and a contact (`res.partner`). |
| Employee record (version) | `hr.version` | In 20.0, contract-type data (dates, schedule, wage fields) is stored as dated "versions" of the employee. |
| Department | `hr.department` | Organisation unit with a manager, e.g. "Workshop", "Installations". |
| Time type | `hr.work.entry.type` | In 20.0 the leave types ("Paid Time Off", "Sick Time Off") are Time Types, configured under Time Off > Configuration > Time Types. Key fields: "Requires Allocation", "Time Off Validation" (None, By HR Responsible, By Time Off Approver, or both). |
| Allocation | `hr.leave.allocation` | Grants an employee N days of a time type, manually or via an accrual plan (`hr.leave.accrual.plan`, days earned over time). |
| Time off request | `hr.leave` | One absence request, approved or refused. |
| Expense | `hr.expense` | One expense line: product (category), amount, receipt, "Paid by" (Employee or Company Card). Statuses: Draft, Submitted, Approved, Posted, In Payment, Paid, Refused. |
| Attendance | `hr.attendance` | One check-in / check-out pair; "Worked Hours" is computed. |
| Job position / Applicant | `hr.job` / `hr.applicant` | An open position and the people applying, moving through stages (`hr.recruitment.stage`). |

**Expense flow in 20.0:** there is no separate "expense report" document any more - each `hr.expense` is submitted and approved on its own. Approving it creates the accounting journal entry (`account.move`); for "Paid by Employee", the company then registers the reimbursement payment.

**Re-invoicing (sale_expense):** an expense product has a "Re-Invoice Costs" field (`reinvoice_policy`: No, At cost, At Sales price). If it is not "No", the expense form shows "Reinvoice to" (`sale_order_id`), where you pick a confirmed sales order. When the expense's journal entry is posted, Odoo adds a line to that sales order so the cost can be invoiced to the customer.

### Settings that matter

- **Employees > Configuration > Settings**: presence display, contract and work permit expiration notice periods. **Employees > Configuration > Time Management > Working Schedules** defines weekly hours (used by Time Off to count days).
- **Time Off > Configuration**: Time Types, Accrual Plans, Company Holidays, Mandatory Days.
- **Expenses > Configuration > Settings**: "Incoming Emails" (let employees send receipts to an email alias that creates expenses) and the Accounting / payment method options. **Expenses > Configuration > Expense Products** defines categories like "Travel" or "Mileage" with their cost and re-invoice policy.
- **Attendances > Configuration > Settings**: Kiosk Mode, "Automatic Check-Out", "Attendance Validation", PIN codes (set per employee).
- **Recruitment > Configuration**: Stages, job boards (email aliases per job position).

### Maple Seating scenario

Installer Jane drives to Acme Offices to install the 10 chairs and pays 45.00 for parking and fuel. In Expenses > My Expenses she creates an expense with product "Travel" (configured with Re-Invoice Costs = At cost), attaches a photo of the receipt, sets "Reinvoice to" = the Acme sales order, and submits it. Her manager approves; the accountant posts the entry and pays Jane back. The Acme order now has an extra 45.00 "Travel" line, invoiced along with the chairs and the assembly hours. Separately, Jane requests two days of Paid Time Off next month, and the workshop staff clock in on a tablet in Kiosk Mode.

### Exercise

1. In Expenses > Configuration > Expense Products, open (or create) a "Travel" product and set Re-Invoice Costs = At cost.
2. As an employee, create an expense of 45.00 with that product, set "Reinvoice to" to the confirmed order from Exercise 1, and click "Submit".
3. As the manager, click "Approve". Open the journal entry (button on the expense) and post it if it is still in draft.
4. Open the sales order.

**Expected result:** the order has a new line "Travel" for 45.00 with delivered quantity 1, and "Create Invoice" proposes it. The expense status moves Submitted > Approved > Posted.

### Pitfall

Mixing up employee, user and contact. A person can be an employee without a login (a workshop worker who only uses the kiosk), and a user without an employee record cannot submit expenses or time off. Also: re-invoicing only works on a confirmed sales order and only for products whose Re-Invoice Costs is not "No" - consultants often forget to set it on the expense product.

---

## 3. Discuss and the chatter (mail)

### Purpose

The `mail` module (installed with almost every app) provides the **Discuss** app (internal chat channels and direct messages) and, more importantly, the **chatter**: the message thread at the side or bottom of nearly every business document - quotations, tasks, invoices, employees, expenses. The chatter answers "who did what, when, and what is next?" without leaving the record. That is why every document has one: a model only has to inherit `mail.thread` to get it.

### Key concepts

| Concept | Technical model | What it is |
|---|---|---|
| Thread / chatter | `mail.thread` (mixin) | Makes a model "talk": messages, logged notes, tracked field changes (e.g. "Stage: New > Done"). |
| Message | `mail.message` | A "Send message" (emailed to followers, visible to the customer) or a "Log note" (internal only). |
| Follower | `mail.followers` | A partner subscribed to a record; receives its messages by email. Customers become followers when you send them a quotation. |
| Activity | `mail.activity`, `mail.activity.type` | A to-do with a due date assigned to a user (call, email, meeting, upload document). Requires the `mail.activity.mixin`. |
| Activity plan | `mail.activity.plan` | A predefined list of activities scheduled in one click (e.g. Employees > Configuration > Onboarding / Offboarding). |
| Email alias | `mail.alias` | An email address that creates or updates records when it receives mail, e.g. a project's email that creates tasks. This "email gateway" also routes customer replies back into the right chatter. |
| Channel | `discuss.channel` | A chat room in Discuss. |

### Settings that matter

- **Settings > General Settings**: the alias domain and outgoing / incoming mail server configuration (look for the Discuss and email-related blocks; incoming mail servers require developer mode).
- **On records with an alias**: e.g. the project form has "Project's Email" and "Accept Emails From"; the Expenses settings have "Incoming Emails".
- Activity types are configured per app (most apps have Configuration > Activity Types).

### Maple Seating scenario

The sales manager schedules a "Call" activity on the Acme quotation for Friday. The customer replies to the quotation email; thanks to the email gateway, the reply appears in the quotation's chatter and the salesperson (a follower) is notified. The project "Customer installations" has the alias `installations@` so that Acme can email a support request that becomes a task.

### Exercise

On any sales order: log an internal note mentioning a colleague with `@`, schedule an activity of type "Call" for tomorrow, add a follower, then change the order's salesperson.

**Expected result:** the chatter shows the note, the planned activity (also visible from the activity clock icon in the top bar), the new follower in the follower counter, and a tracking message for the salesperson change.

### Pitfall

Using "Send message" when you meant "Log note": messages are emailed to all followers - including the customer. Train users to check the button before writing internal comments.

---

## 4. Website and eCommerce

### Purpose

The **Website** app (`website`) is a drag-and-drop site builder. **eCommerce** (`website_sale`) adds a shop: product pages, a cart, checkout and online payment. The key insight for a consultant: a webshop order is just a normal `sale.order` with a `website_id`. Everything you learnt about sales, delivery and invoicing still applies.

### Key concepts

| Concept | Technical model | What it is |
|---|---|---|
| Website | `website` | One site (domain, theme, language, pricelists). Multi-website is possible. |
| Published product | `product.template` | Visible in the shop when "Published" (`is_published`) is on and it can be sold (`sale_ok`). |
| eCommerce category | `product.public.category` | Shop navigation categories (separate from internal product categories). |
| Cart | `sale.order` | A cart is a draft quotation linked to the visitor. Unpaid carts appear under Abandoned Carts (`is_abandoned_cart`). |
| Payment provider | `payment.provider` | A connector to a payment service: `payment_stripe`, `payment_paypal`, `payment_adyen`, `payment_mollie`... plus `payment_demo` (fake payments for testing) and `payment_custom` (Wire Transfer). Fields "Published" and "Live" (off = test mode). |
| Payment transaction | `payment.transaction` | One payment attempt: Draft, Pending, Authorized, Confirmed, Canceled, Error. |

**From click to delivery:**

1. The visitor adds the Ergo Chair (Grey) to the cart - Odoo creates or updates a draft `sale.order` for the website.
2. At checkout, the visitor gives an address and chooses a delivery method (`delivery.carrier`) and a payment method.
3. The provider reports the payment; Odoo updates the `payment.transaction`.
4. When the transaction is Confirmed (and the amount matches), Odoo confirms the sales order. With a Pending payment such as Wire Transfer, the quotation is only marked as sent and waits.
5. Confirmation triggers the normal flow: with Inventory installed (`website_sale_stock`), a delivery order (`stock.picking`) is created; invoicing follows the product's Invoicing Policy, or is automatic if the setting is enabled.

### Settings that matter

- **Website > Configuration > Settings**, eCommerce section: "Customer Accounts" (guest checkout or not), "Display Product Prices" (tax included or excluded), "Continue selling when out-of-stock", invoicing options (automatic invoice), "Order Confirmation" email, abandoned cart emails, "Orders Assignment" (default salesperson / team), "Click & Collect".
- **Website > Configuration > eCommerce > Payments**: activate and configure payment providers. **... > Deliveries**: shipping methods.
- **Website > eCommerce > Products > Products** and **Categories**: what is published and how it is grouped. **Website > eCommerce > Orders > Orders / Abandoned Carts** to follow online sales.

### Maple Seating scenario

Maple Seating publishes the Ergo Chair (with its Black/Grey variants) and the Task Stool in the shop category "Office chairs". The Assembly service is not published (it needs a quotation). For the launch they use the Demo provider to test, then switch to a real provider in Live mode. A customer buys two Grey Ergo Chairs online; the order appears under Website > eCommerce > Orders, is confirmed automatically on payment, and the warehouse sees a new delivery to pick.

### Exercise

1. Publish the "Ergo Chair" (use the "Published" toggle or "Go to Website" and publish from the site).
2. Enable the "Demo" payment provider in Website > Configuration > eCommerce > Payments and make sure it is published.
3. Open the shop in a private browser window, buy one Grey Ergo Chair as a guest, and pay with the demo provider (choose a successful outcome).
4. Back in the backend, open the order.

**Expected result:** a confirmed sales order (state "Sales Order") with the website set, a related payment transaction in Confirmed state, and - if Inventory is installed - a delivery order ready to process.

### Pitfall

Publishing products without checking stock and pricing settings: by default the shop may sell out-of-stock items, and the price shown follows the website's pricelist and tax display setting, not necessarily the price you see in the backend. Also, leaving a real provider in test mode (Live off) means "paid" orders were never actually paid.

---

## 5. Point of Sale

### Purpose

The **Point of Sale** (`point_of_sale`) is a touch-screen cash register running in the browser, designed for the showroom counter: fast product selection, barcode scanning, receipts, cash and card payments, and it keeps working briefly if the network drops. Behind it, Odoo groups all sales of a shift into a **session**, and closing the session writes the stock moves and accounting entries.

`pos_restaurant` adds floor plans, tables, courses and kitchen order printing for bars and restaurants (enabled per POS with "Is a Bar/Restaurant"). Maple Seating does not need it, but you will meet it on hospitality projects.

### Key concepts

| Concept | Technical model | What it is |
|---|---|---|
| POS configuration | `pos.config` | One register / shop, e.g. "Showroom". Holds its payment methods, pricelists, receipt settings. |
| Session | `pos.session` | One opening-to-closing period of a register. States: Opening Control, In Progress, Closing Control, Closed & Posted. |
| POS order | `pos.order` / `pos.order.line` | A ticket. It is not a `sale.order`. |
| Payment method | `pos.payment.method` | Type Cash, Bank (card) or Customer Account (pay later); linked to a journal. Card terminals integrate through modules such as `pos_stripe`, `pos_adyen`. |
| Payment | `pos.payment` | One payment on a POS order. |
| Floor / table | `restaurant.floor`, `restaurant.table` | From `pos_restaurant`. |

**Stock impact (`pos_stock`):** in 20.0, stock handling for the POS lives in the `pos_stock` bridge, auto-installed with Inventory. The setting "Update quantities in stock" decides whether each order creates its own delivery picking ("In real time", the default) or one picking is created for the whole session ("At the session closing").

**Accounting impact:** individual POS orders do not each create an invoice. When the session is closed, Odoo posts a summarised journal entry (sales by income account and tax, one receivable per payment method) and records any cash difference counted at closing. Only orders where the customer asked for an invoice get an individual `account.move`.

### Settings that matter

- **Point of Sale > Configuration > Settings** (choose the POS at the top): Payment Methods, "Advanced Cash Control" is enabled automatically when a cash method exists, "Log in with Employees", "Flexible Pricelists", "Flexible Taxes", "Closing Entry by product", payment terminals, receipt printers, "Is a Bar/Restaurant".
- **Point of Sale > Configuration > Payment Methods**: journal per method.
- **Point of Sale > Products**: which products are available in POS (`available_in_pos`) and POS categories.

### Maple Seating scenario

The showroom has one register "Showroom" with two payment methods: Cash and Card. Each morning the sales assistant opens a session and counts the cash drawer. During the day she sells three Task Stools and one Black Ergo Chair; each sale removes stock from the warehouse immediately. At 6 pm she closes the session, counts the cash, and Odoo posts one journal entry for the day's showroom sales.

### Exercise

1. From Point of Sale > Dashboard, open a session on the demo shop (make sure the "Task Stool" is available in POS).
2. Sell two Task Stools paid in cash and one paid by card (Bank method).
3. Close the session from the POS, entering the counted cash.
4. In Point of Sale > Orders > Sessions, open the closed session.

**Expected result:** the session is "Closed & Posted"; its smart buttons show the orders, the payments, the journal entry created at closing, and (with Inventory) the delivery pickings. The Task Stool's on-hand quantity has decreased by 3.

### Pitfall

Leaving sessions open for days. Until a session is closed, its sales are not posted to accounting (and, with "At the session closing", stock is not updated either), so reports look wrong. Train shops to close every day.

---

## 6. Email Marketing, Events and Surveys

### Purpose

Three lighter apps for marketing and customer engagement:

- **Email Marketing** (`mass_mailing`) - design newsletters, send them to mailing lists or filtered contacts, and track opens, clicks and bounces.
- **Events** (`event`, `website_event`) - organise events, sell or give away tickets, register attendees; `website_event` publishes them on the website, and `event_sale` / `website_event_sale` sell paid tickets.
- **Surveys** (`survey`) - questionnaires, quizzes, live sessions and certifications.

### Key concepts

| Concept | Technical model | What it is |
|---|---|---|
| Mailing | `mailing.mailing` | One campaign email with its recipients and statistics. |
| Mailing list / contact | `mailing.list`, `mailing.contact` | Subscribers that are not necessarily customers. |
| Mailing trace | `mailing.trace` | Per-recipient delivery and engagement status. |
| Event / ticket | `event.event`, `event.event.ticket` | The event and its ticket types. |
| Registration | `event.registration` | One attendee. |
| Survey | `survey.survey` | Survey Type: Survey, Live session, Assessment, Custom. "Is a Certification" for graded tests. |
| Answer | `survey.user_input` | One participant's submission. |

### Settings that matter

- **Email Marketing > Configuration > Settings**: mailing campaigns, blacklist options, a dedicated mail server.
- **Events > Configuration > Settings** and Event Templates: ticketing, online registration, automatic reminder emails (Mail Schedulers).
- Surveys have no global settings worth noting; options are on each survey (access mode, scoring, time limit).

### Maple Seating scenario

Maple Seating hosts a "Showroom open day" (Events, published on the website with free tickets), sends an invitation newsletter to its "Office managers" mailing list (Email Marketing), and after the day sends a short satisfaction survey to attendees (Surveys).

### Exercise

Create an event "Showroom open day" with one free ticket, publish it on the website, and register yourself from the website. Then create a two-question survey and answer it once using its share link.

**Expected result:** the event shows one attendee (Events > Attendees or the event's smart button), and the survey shows one completed participation under its results.

### Pitfall

Sending a mass mailing from the default mail server without checking deliverability and opt-out: recipients who unsubscribe are blacklisted, and large sends from a misconfigured domain end up in spam. Test with a small list first.

---

## 7. Dashboards

### Purpose

The **Dashboards** app (`spreadsheet_dashboard`) shows ready-made, spreadsheet-based dashboards (KPIs, charts, pivot tables) grouped by sections such as Sales, Inventory or Accounting. Each app contributes its dashboards through small auto-installed modules (for example `spreadsheet_dashboard_hr_timesheet`). Dashboards respect access rights: a user only sees data they are allowed to see.

### Key concepts

| Concept | Technical model | What it is |
|---|---|---|
| Dashboard | `spreadsheet.dashboard` | One spreadsheet dashboard with its data sources. |
| Section | `spreadsheet.dashboard.group` | A group of dashboards in the left menu. |
| Share link | `spreadsheet.dashboard.share` | A frozen, shareable snapshot. |

**Settings:** Dashboards > Configuration > Dashboards and Sections (choose which dashboards are visible and to which user groups). Editing dashboards as spreadsheets is an Enterprise feature; in Community you use the provided ones.

**Scenario and exercise:** Maple Seating's manager opens Dashboards each Monday to check sales and timesheet KPIs. *Exercise:* open the Dashboards app, pick a Sales-related dashboard and change its date filter. *Expected result:* figures update for the chosen period. *Pitfall:* dashboards show only what the user can access - a manager who "sees nothing" usually lacks rights on the underlying app.

---

## Apps you will meet in Enterprise

These are **not** in this repository. Customers often ask about them; know what they are, then check the official documentation.

| App | Status | One-line description |
|---|---|---|
| Helpdesk | Enterprise only | Support tickets with SLAs, often combined with timesheets. |
| Field Service | Enterprise only | On-site interventions planned and executed from mobile (relevant for installers). |
| Planning | Enterprise only | Shift and resource scheduling. |
| Payroll | Enterprise only | Payslips and salary rules, country-specific. |
| Appraisals | Enterprise only | Employee evaluation cycles. |
| Sign | Enterprise only | Electronic signature of documents. |
| Documents | Enterprise only | Centralised document management. |
| Knowledge | Enterprise only | Internal wiki. |
| Studio | Enterprise only | No-code customisation of models, views and reports. |
| Rental | Enterprise only | Renting products by period. |
| Subscriptions | Enterprise only | Recurring contracts and invoicing. |
| Marketing Automation | Enterprise only | Multi-step automated marketing campaigns. |

## Self-check

1. What two fields on a service product decide that selling it creates a task and invoices the hours worked?
<details><summary>Answer</summary>
"Create on Order" (`service_tracking`) set to Task (or Project & Task), and "Invoicing Policy" (`service_policy`) set to Based on Timesheets. The bridge modules `sale_project` and `sale_timesheet` provide this behaviour.
</details>

2. In which model is a timesheet entry stored, and why does that matter?
<details><summary>Answer</summary>
`account.analytic.line`. Because timesheets are analytic lines, their cost (employee Hourly Cost x hours) appears in analytic and project margin reports next to invoices and vendor bills.
</details>

3. Jane's expense of 45.00 should be billed to Acme. What must be configured, and when does the line appear on the sales order?
<details><summary>Answer</summary>
The expense product needs "Re-Invoice Costs" = At cost or At Sales price, and the expense needs "Reinvoice to" set to a confirmed sales order. The line is added when the expense's journal entry is posted.
</details>

4. What is the difference between "Send message" and "Log note" in the chatter?
<details><summary>Answer</summary>
"Send message" is emailed to all followers, possibly including the customer. "Log note" is internal and only notifies people you mention.
</details>

5. A customer pays online with the Demo provider. Which records are created, in order?
<details><summary>Answer</summary>
A draft `sale.order` (the cart, linked to the website), a `payment.transaction`, then on a Confirmed transaction the order is confirmed, which creates a delivery `stock.picking` (with Inventory) and later an invoice depending on the invoicing settings.
</details>

6. When does a POS sale appear in accounting?
<details><summary>Answer</summary>
When the session is closed: Odoo posts a summarised journal entry for the session. Only orders invoiced individually get their own customer invoice.
</details>

7. In Odoo 20.0, where do you configure leave types such as "Paid Time Off"?
<details><summary>Answer</summary>
Time Off > Configuration > Time Types. They are stored as `hr.work.entry.type` records with fields such as "Requires Allocation" and "Time Off Validation".
</details>

8. A customer wants support tickets and a digital signature on quotations. What do you tell them about Community?
<details><summary>Answer</summary>
Helpdesk and Sign are Enterprise only; they are not available in Odoo Community. You can approximate tickets with a Project fed by an email alias, but that is a workaround, not the same product.
</details>

## Further practice

- Repeat Exercise 1 with Invoicing Policy "Prepaid/Fixed Price" and compare what the invoice contains before any time is logged.
- Set the POS "Update quantities in stock" option to "At the session closing", run a session, and compare the pickings with the real-time mode.
- Try a Wire Transfer (`payment_custom`) checkout in the shop and observe that the order stays a quotation until you confirm it.
- Browse the official user documentation for each app: https://www.odoo.com/documentation/master/applications.html
- Take the free functional courses on Odoo eLearning: https://www.odoo.com/slides
