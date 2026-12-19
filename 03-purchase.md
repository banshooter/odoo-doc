---
title: "03 - Purchase"
---

# 03 - Purchase

> Consultant Path, chapter 3 of 11. Previous: [02 - Sales and CRM](02-sales-crm.md). Next: [04 - Inventory](04-inventory.md). Back to the [learning path](README.md).

Maple Seating Co. cannot build an Ergo Chair without seats, wheels and frames, and it buys all of them from vendors. This chapter covers how Odoo handles buying: asking vendors for prices, ordering, receiving the goods and paying the vendor's bill, plus the controls that stop the company paying for things it never got.

## What you will learn

- The difference between a request for quotation (RFQ) and a purchase order (PO), and the status flow of a `purchase.order`.
- How vendor pricelists (`product.supplierinfo`) decide which vendor, price and planned date Odoo proposes.
- How to add controls: approval of large orders (double validation), locking confirmed orders, and paying bills based on received quantities.
- When to use purchase agreements (blanket orders, purchase templates) and alternative RFQs (calls for tenders).
- How Purchase connects to Inventory (receipts, reordering rules, the "Buy" route, dropshipping), to Accounting (vendor bills), to Sales and to Manufacturing.
- Where to find purchase reporting.

## The business process

In plain words: someone at Maple Seating notices they need something, such as 200 wheels. The buyer asks one or more vendors for a price. That request is a **Request for Quotation (RFQ)**. Once the buyer accepts a vendor's offer, the RFQ is confirmed and becomes a **Purchase Order (PO)**, which is a commitment to buy. The vendor delivers the goods and the warehouse records a **receipt** (an incoming transfer in Inventory). The vendor then sends a **vendor bill** (the vendor's invoice), and accounting records and pays it.

In Odoo, RFQs and POs are the same record (`purchase.order`). Only the status changes:

```
  Need detected                      (manual, reordering rule, MTO, sales order, manufacturing order)
       |
       v
  +---------+  Send RFQ   +----------+  Confirm Order  +-------------+   amount over limit and
  |   RFQ   | ----------> | RFQ Sent | --------------> | To Approve  |   buyer is not a manager
  | (draft) |             |  (sent)  |        |        | (to approve)|
  +---------+             +----------+        |        +------+------+
       |                                      |               | Approve Order (Purchase Administrator)
       +------------- Confirm Order ----------+               v
                                              +------> +----------------+
                                                       | Purchase Order |
                                                       |   (purchase)   |
                                                       +-------+--------+
                                                               |
                         +-------------------------------------+-------------------------------+
                         v                                                                     v
               Receipt (stock.picking)                                            Vendor bill (account.move)
               Inventory: Validate                                               qty to bill = ordered qty or
               -> updates "Received" on PO lines                                 received qty (Control Policy)
                         |                                                                     |
                         +----------------> 3-way check: PO = receipt = bill <-----------------+
```

The status values on a `purchase.order` are: RFQ (`draft`), RFQ Sent (`sent`), To Approve (`to approve`), Purchase Order (`purchase`) and Cancelled (`cancel`). Two separate statuses follow what happens after confirmation: **Receipt Status** (Not Received / Partially Received / Fully Received) and **Billing Status** (`invoice_status`: Nothing to Bill / Waiting Bills / Fully Billed).

## Key concepts

| Concept | What it means | Where in Odoo (technical model name) |
| --- | --- | --- |
| Request for Quotation (RFQ) | A draft order sent to a vendor to ask for price and delivery date. No commitment yet. | Purchase > Orders > Requests for Quotation (`purchase.order`, state `draft`/`sent`) |
| Purchase Order (PO) | A confirmed RFQ: you are committed to buy. Triggers the receipt when Inventory is installed. | Purchase > Orders > Purchase Orders (`purchase.order`, state `purchase`) |
| PO line | One product, quantity and price on the order. Tracks Received and Billed quantities. | `purchase.order.line` |
| Vendor | A contact you buy from. Any contact can be a vendor. | Purchase > Orders > Vendors (`res.partner`) |
| Vendor pricelist | "Vendor X sells product Y at price P from quantity Q, delivered in N days." | Purchase > Configuration > Vendor Pricelists, or the product's Purchase tab (`product.supplierinfo`) |
| Lead time | Days between confirming the PO and receiving the goods. Odoo uses it to compute the expected arrival date. | `product.supplierinfo` field `delay` ("Lead Time") |
| Control Policy | Whether you bill what you ordered or what you received. | Product form, Purchase tab (`product.template` field `purchase_method`) |
| Receipt | The incoming transfer that brings goods into the warehouse. | Inventory (`stock.picking`, created by `purchase_stock`) |
| Vendor bill | The vendor's invoice, recorded in accounting. | Invoicing > Vendors > Bills (`account.move`, type `in_invoice`) |
| Purchase agreement | A framework deal with a vendor: blanket order (agreed prices over a period) or purchase template. | Purchase > Orders > Purchase Agreements (`purchase.requisition`, module `purchase_requisition`) |
| Alternative RFQs / call for tenders | Several linked RFQs for the same need, sent to different vendors so you can compare them. | Alternatives tab on the RFQ (`purchase.order.group`, module `purchase_alternative`) |
| Reordering rule | "When stock falls below min, buy up to max." Can create RFQs automatically. | Inventory > Operations > Procurement > Replenishment (`stock.warehouse.orderpoint`) |
| Route | A set of rules that says how a product is obtained (Buy, Manufacture, Dropship, Replenish on Order (MTO)). | Product form, Inventory tab, "Routes" (`stock.route`) |
| Purchase analysis | Pivot/graph report on purchase lines: amounts, quantities ordered/received/billed, days to receive. | Purchase > Reporting > Purchase (`purchase.report`) |

## Configuration that changes behavior

Most settings are in **Purchase > Configuration > Settings** (you need the Purchase "Administrator" access right). Some live in Inventory settings.

| Setting (label) | Technical name | What it changes | Enable it when |
| --- | --- | --- | --- |
| Purchase Order Approval + Minimum Amount | `po_order_approval`, `po_double_validation_amount` (company field, default 5,000; the setting stores `po_double_validation` = `two_step` on the company) | Orders whose total (taxes included, converted to company currency) is at or above the minimum amount go to **To Approve** instead of being confirmed. Only members of `purchase.group_purchase_manager` (Purchase "Administrator") see the **Approve Order** button. A manager who confirms an order skips the approval. | The client wants a second pair of eyes on large spends. |
| Lock Confirmed Orders | `lock_confirmed_po` (company field `po_lock` = `lock`) | Confirmed POs are locked and cannot be edited. An administrator can click **Unlock**. Locked orders cannot be cancelled. | Audit or compliance needs: what was sent to the vendor must not change silently. |
| Warnings | `group_warning_purchase` (group `purchase.group_warning_purchase`) | Lets you write a warning message on a vendor or product that shows on the PO. | "Warn buyers that vendor X is on credit hold." |
| Purchase Agreements | `module_purchase_requisition` | Installs `purchase_requisition`: blanket orders and purchase templates. | The client negotiates yearly prices or reorders the same basket often. |
| Purchase Alternative | `module_purchase_alternative` | Installs `purchase_alternative`: create alternative RFQs and compare product lines across vendors. | The client runs calls for tenders or always asks 2-3 vendors. |
| Receipt Reminder | `group_send_reminder` (group `purchase.group_send_reminder`, on by default) | Allows automatic e-mail reminders to the vendor before the expected receipt date (configured per vendor). | Vendors are often late. |
| 3-way matching | `module_account_3way_match` | (Enterprise only) Adds a "should be paid" check on bills based on receipts. | Strict accounts-payable control. In Community, use the Control Policy plus the **Bill Matching** smart button instead. |
| Variants / Variant Grid Entry | `group_product_variant`, `module_purchase_product_matrix` | Buy products with attributes; the grid adds several variants at once. | Maple buys grey and black seat covers. |
| Units of Measure and Packagings | `group_uom` | Shows units on documents. There is no separate "purchase unit" field on the product: each vendor pricelist line has its own unit (`product.supplierinfo` field `uom_id`, for example a "Box of 50" unit), while the product keeps its stock unit (`uom_id`) and optional extra **Packagings** (`uom_ids`). | Vendor sells by box, you count by piece. |
| Dropshipping | `module_stock_dropshipping` (shown when Sales is installed; also in Inventory settings) | Installs `stock_dropshipping` and the "Dropship" route. | Vendor ships directly to the customer. |
| Replenish on Order (MTO) | `replenish_on_order` (Inventory managers only) | Activates the "Replenish on Order (MTO)" route: a confirmed sales order triggers a PO (or MO) for exactly that need. | Made-to-order or expensive items you do not stock. |
| Days to Purchase (Inventory settings) | `days_to_purchase` (company field) | Extra days added before the order date, to give buyers time to confirm. Used in scheduling. | Purchasing is slow to approve orders. |

Product-level options, on the product form:

- **Purchase tab**: the vendor list (`seller_ids`: vendor, price, quantity, lead time) and the **Control Policy** (`purchase_method`): "On ordered quantities" or "On received quantities". For goods the default is "On received quantities", for services it is "On ordered quantities".
- **Inventory tab, Routes**: tick **Buy** (`purchase_stock.route_warehouse0_buy`) so that replenishment creates RFQs. Tick **Dropship** or **Replenish on Order (MTO)** where needed.
- **Services** (with `sale_purchase`): the field **Create on Order** (`service_tracking`) can be set to "Subcontracting RFQ", so selling the service creates an RFQ to the service's vendor.

How Odoo picks the vendor line: when a product is added to an RFQ, Odoo looks at the vendor pricelist lines for that vendor and checks the quantity (`min_qty`), the validity dates (`date_start`/`date_end`) and the unit. The matching line with the best priority (`sequence`) gives the price, and its `delay` gives the expected arrival date. Automatic replenishment uses the first valid vendor line to decide which vendor gets the RFQ.

## Typical client requirements and how to meet them

1. **"Wheels are cheaper if we buy 500 or more."** Standard. Add two vendor pricelist lines for the wheel vendor: quantity 1 at 1.20, quantity 500 at 0.95. The PO line price changes when the quantity crosses 500. No customization.
2. **"Orders above 5,000 must be approved by the operations manager."** Standard. Enable Purchase Order Approval with Minimum Amount 5,000. Give the operations manager the Purchase "Administrator" right and buyers the "User" right. Note: there is only one approval level and one amount for the company. Approval chains by amount, department or category need customization (or the Enterprise Approvals app).
3. **"We only pay for what actually arrived."** Standard. Keep components on Control Policy "On received quantities". The bill created from the PO then proposes the received quantity only. The full automatic "do not pay" status is the 3-way matching option (Enterprise only).
4. **"We negotiated a yearly price for frames with one supplier."** Standard. Create a blanket order (Purchase Agreements). When you **Confirm** it, Odoo creates vendor pricelist lines at the agreed prices, and every new PO for that vendor uses them. The agreement shows how much has been ordered so far.
5. **"For seats, we always ask three vendors and pick the best."** Standard. Use Purchase Alternative: from the first RFQ, **Create Alternative** for each other vendor, then **Compare Product Lines** and **Choose** the best line per product. When you confirm one, Odoo asks whether to **Cancel Alternatives** or **Keep Alternatives**.
6. **"Never run out of wheels; buy automatically."** Standard. Give the product a vendor and the **Buy** route, and create a reordering rule (min/max) with trigger "Auto". The scheduler creates or adds to an RFQ. Details are in chapter 04.
7. **"Desk lamps we resell are shipped by the vendor straight to our customer."** Standard. Install Dropshipping and tick the Dropship route on the product. Confirming the sales order creates an RFQ whose delivery address is the customer. No stock goes through the warehouse.
8. **"When the workshop is short of frames for a manufacturing order, purchasing should know which order needs them."** Standard with `purchase_mrp`: POs generated for manufacturing needs show a link to the manufacturing order (smart button) and the reverse. Details are in the Manufacturing chapter.
9. **"Some on-site Assembly service is done by a freelance installer."** Standard with `sale_purchase`: set the Assembly service product's **Create on Order** to "Subcontracting RFQ" and add the freelancer as vendor. Each confirmed sales order line creates an RFQ to the freelancer.
10. **"Our PO PDF must show our internal project code and a special legal clause."** Partly standard. Terms and conditions can be added as a note on the order. A new field on the PO and on its printed layout needs a small customization (or Studio, Enterprise only).

## Hands-on exercises

Start a demo database with all modules used in this chapter:

```
./odoo-bin -d consult --with-demo -i purchase_stock,purchase_requisition,purchase_alternative,stock_dropshipping,sale_management
```

`stock_dropshipping` also installs `sale_purchase`, `sale_stock` and `sale_purchase_stock`. Log in as `admin` / `admin`. First, rename the company to Maple Seating Co. (Settings > Users & Companies > Companies) and create these products in Purchase > Products > Products, product type **Goods** with inventory tracked: "Seat Cushion", "Caster Wheel", "Steel Frame".

### Exercise 1 - Vendor pricelists and the RFQ-to-PO flow

1. Create two vendors from Purchase > Orders > Vendors: "Comfy Seats Ltd" and "RollFast Wheels".
2. Open "Caster Wheel", Purchase tab. Add RollFast Wheels with quantity 1, price 1.20, lead time 7; add a second line for RollFast Wheels with quantity 500, price 0.95, lead time 10.
3. Purchase > Orders > Requests for Quotation > **New**. Vendor: RollFast Wheels. Add Caster Wheel, quantity 100. Note the price and expected arrival date. Change the quantity to 600.
4. Click **Send RFQ** (then send or close the e-mail dialog), then **Confirm Order**.

**Expected result:** the price goes from 1.20 to 0.95 when the quantity reaches 600, and the expected arrival date moves accordingly. After confirmation the status is "Purchase Order", and a **Receipt** smart button appears.

### Exercise 2 - Receipt, control policy and the vendor bill

1. On the Caster Wheel product, check that the Control Policy is "On received quantities".
2. Open the PO from Exercise 1, click **Receive**, set the received quantity to 400 instead of 600 and **Validate**. When asked, choose to create a backorder (a second receipt for the remaining 200).
3. Go back to the PO: the "Received" column shows 400.
4. In Purchase > Orders > Purchase Orders, select the PO in the list and click **Create Bills**.
5. Repeat steps 1-4 on a new PO with a product whose Control Policy is "On ordered quantities" and compare.

**Expected result:** the first bill proposes 400 wheels (received), not 600. The PO Billing Status stays "Waiting Bills" until the remaining 200 are received and billed. With "On ordered quantities", the bill proposes the full ordered quantity even before any receipt.

### Exercise 3 - Double validation

1. Purchase > Configuration > Settings: enable **Purchase Order Approval**, Minimum Amount 5,000. Save.
2. Settings > Users & Companies > Users: create the user "Buyer Maple" with Purchase access "User" and Inventory access "User". Give the user a password so you can log in as them.
3. Log in as Buyer Maple. Create an RFQ to Comfy Seats Ltd for 200 Seat Cushion at 30.00 and click **Confirm Order**.
4. Log back in as admin, open the order and click **Approve Order**.

**Expected result:** as Buyer Maple the order goes to status "To Approve" (total 6,000 plus tax is above 5,000) and no receipt is created. After admin approves, it becomes a Purchase Order and the receipt appears. An order of 100 cushions (3,000) would have been confirmed directly.

### Exercise 4 - Blanket order and call for tenders

1. Purchase > Orders > Purchase Agreements > **New**. Agreement Type: Blanket Order. Vendor: Comfy Seats Ltd. Line: Seat Cushion, quantity 1,000, unit price 27.00. Click **Confirm**.
2. Open the Seat Cushion product, Purchase tab: a new vendor line at 27.00 is there.
3. Create a new RFQ to Comfy Seats Ltd for 50 cushions and select the agreement in the **Agreement** field.
4. Create a vendor "Budget Foam Inc" and a new RFQ for it with 50 Seat Cushion at 25.00. Open the **Alternatives** tab, click **Create Alternative**, choose Comfy Seats Ltd and keep "Copy Products" ticked.
5. Click **Compare Product Lines**, then **Choose** the cheapest line. Confirm the chosen RFQ.

**Expected result:** the blanket order line price (27.00) is used automatically on the RFQ to Comfy Seats, and the agreement shows the ordered quantity. In the comparison, both vendors' lines are side by side. Confirming one RFQ opens a dialog offering **Cancel Alternatives** or **Keep Alternatives**.

### Exercise 5 - Replenishment, MTO and dropshipping triggers

1. On "Steel Frame", tick the **Buy** route (Inventory tab) and make sure a vendor is set on the Purchase tab.
2. Inventory > Operations > Procurement > Replenishment: create a rule for Steel Frame with min 20, max 50. Click **Order** on the line.
3. Create a product "Desk Lamp" (Goods, can be sold and purchased), vendor Comfy Seats Ltd, and tick the **Dropship** route.
4. In Sales, create a quotation for a customer (for example Azure Interior) with 2 Desk Lamps and confirm it.

**Expected result:** step 2 creates an RFQ for 50 Steel Frames (on hand is 0, so Odoo orders up to max) with the reordering rule as source. Step 4 creates an RFQ to Comfy Seats Ltd whose delivery goes to the customer; once confirmed, a dropship transfer is visible in Inventory > Operations > Transfers > Dropships.

### Exercise 6 - Purchase reporting

1. Purchase > Reporting > Purchase. Switch to the pivot view.
2. Group rows by Vendor and columns by Product. Add the measures "Qty Ordered", "Qty Received", "Qty Billed" and "Days to Receive".

**Expected result:** you see, per vendor, what was ordered, received and billed, and the average delay. Any gap between Qty Received and Qty Billed is a bill to chase or a receipt to check.

## Questions clients ask

**Is an RFQ a different document from a purchase order?**
No. It is the same record. "RFQ" is the draft status; after **Confirm Order** the same record (same reference, for example P00012) becomes a Purchase Order.

**Can we change a PO after confirming it?**
Yes, unless Lock Confirmed Orders is enabled. Increasing a quantity updates the receipt. If orders are locked, a Purchase Administrator must **Unlock** first. A PO with a posted bill cannot be cancelled until the bill is cancelled.

**Why did Odoo propose the wrong vendor or price?**
Odoo uses the vendor pricelist lines: their order (priority), minimum quantity, validity dates and unit. Check the product's Purchase tab. An expired date or a quantity below the minimum makes Odoo fall back to another line or to no price at all.

**Can the vendor's invoice be checked against what we received?**
Yes. With Control Policy "On received quantities", a bill created from the PO only proposes received quantities, and the PO shows Received and Billed per line. The automated "should be paid" status from 3-way matching is Enterprise only.

**Can one bill cover several POs, or one PO have several bills?**
Both. Select several POs from the same vendor in the list and click **Create Bills**, or add PO lines to a draft bill with the **Auto-Complete** field. Partial deliveries naturally lead to several bills per PO.

**Do I have to create every PO by hand?**
No. Reordering rules, the MTO route, manufacturing needs (with `purchase_mrp`), dropshipping and subcontracted services (with `sale_purchase`) all create RFQs automatically. Buyers then review and confirm them. If an RFQ for that vendor is still in draft, Odoo adds the new need to it instead of creating another one.

**Can we have different approval levels per department?**
Not in standard Community: one threshold per company, one approver group. More complex rules need customization.

## Common mistakes

| Mistake | Consequence | Avoid it by |
| --- | --- | --- |
| Setting stocked components to Control Policy "On ordered quantities" | Bills for goods that never arrived get paid. | Use "On received quantities" for goods. Keep "ordered" for services and prepayments. |
| No vendor on a product that has the Buy route | Replenishment cannot create an RFQ and raises an exception in the replenishment report. | Always fill the Purchase tab vendor line when you tick Buy. |
| Forgetting the lead time (or leaving 1 day) | Expected dates are wrong, and reordering triggers too late, so you run out of stock. | Ask the client for real vendor lead times and enter them on each vendor line. |
| Testing double validation as admin | The order confirms directly because managers skip approval, so you conclude "approval does not work". | Test with a user who only has the Purchase "User" right. |
| Using a purchase template when the client meant a blanket order | No vendor price lines are created, so negotiated prices are not applied. | Blanket order = agreed prices with one vendor over a period. Template = a reusable list of products and quantities. |
| Creating the vendor bill from scratch instead of from the PO | No link between bill and PO: Billed quantities stay at 0 and the PO stays "Waiting Bills" forever. | Create bills from the PO list (**Create Bills**), the **Upload Bill** button, or the bill's **Auto-Complete** field. |
| Leaving many alternative RFQs open | Duplicate orders sent, confusing reports. | When confirming the winner, choose **Cancel Alternatives**. |

## Self-check

1. What is the technical difference between an RFQ and a PO in Odoo?
<details><summary>Answer</summary>
None in terms of model: both are `purchase.order`. Only the `state` differs: `draft`/`sent` for an RFQ, `purchase` for a confirmed purchase order.
</details>

2. A buyer with the Purchase "User" right confirms a 4,000 order, with the approval minimum set at 5,000. What happens? And for 7,000?
<details><summary>Answer</summary>
4,000: the order is confirmed directly (below the threshold). 7,000: it goes to "To Approve" and a Purchase Administrator must click Approve Order. The comparison uses the total including taxes.
</details>

3. Which three fields of a vendor pricelist line most influence the RFQ, and how?
<details><summary>Answer</summary>
Price (`price`) gives the unit price; Quantity (`min_qty`) says from which quantity that price applies; Lead Time (`delay`) sets the expected arrival date. Validity dates and priority also matter.
</details>

4. 600 wheels ordered, 400 received, Control Policy "On received quantities". How many does a bill created from the PO propose?
<details><summary>Answer</summary>
400. The quantity to bill is received minus already billed. With "On ordered quantities" it would be 600.
</details>

5. What does confirming a blanket order do that a purchase template does not?
<details><summary>Answer</summary>
It creates vendor pricelist lines (`product.supplierinfo`) with the agreed prices, so new POs to that vendor use them automatically. It also tracks ordered quantities against the agreement. A template only pre-fills products and quantities on new RFQs.
</details>

6. Name three things that can create an RFQ automatically and the module each needs.
<details><summary>Answer</summary>
Reordering rules or MTO with the Buy route (`purchase_stock`), a manufacturing order's component needs (`purchase_mrp`), a sales order for a dropshipped product (`stock_dropshipping`), a sold service set to "Subcontracting RFQ" (`sale_purchase`).
</details>

7. Is 3-way matching available in Community?
<details><summary>Answer</summary>
The automated option (`module_account_3way_match`) is Enterprise only. In Community you get the building blocks: Control Policy on received quantities, Received/Billed quantities on PO lines, Billing Status and the Bill Matching smart button.
</details>

8. In a dropship flow, where do the goods go and which documents exist?
<details><summary>Answer</summary>
From the vendor straight to the customer, never into Maple's warehouse. There is a sales order, a purchase order to the vendor and one dropship transfer (vendor to customer), plus the customer invoice and vendor bill.
</details>

## Further practice

- Redo Exercise 2 with partial receipts and two bills, and watch the PO Billing Status go from "Waiting Bills" to "Fully Billed".
- Install `purchase_mrp` (`-i purchase_mrp`), create a bill of materials for Ergo Chair using Steel Frame, set Steel Frame to Buy, and confirm a manufacturing order without stock: follow the links between the MO and the generated RFQ.
- Set up the Assembly service with **Create on Order** = "Subcontracting RFQ" and a freelancer vendor, sell 3 hours, and find the RFQ created.
- Open a vendor's form and look at the purchase statistics and receipt reminder options. With Inventory installed, check the vendor's On-Time Delivery Rate after a late receipt.
- Read the Purchase section of the official documentation: https://www.odoo.com/documentation/master/applications.html, and follow the Purchase courses on Odoo eLearning: https://www.odoo.com/slides
- Continue with [04 - Inventory](04-inventory.md), where receipts, routes and reordering rules are covered in detail.
