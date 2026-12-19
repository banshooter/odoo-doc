---
title: "04 - Inventory"
---

# 04 - Inventory

> Consultant Path, chapter 4 of 11. Previous: [03 - Purchase](03-purchase.md). Next: [05 - Accounting and Invoicing](05-accounting.md). Back to the [learning path](README.md).

Inventory is the operational heart of most Odoo projects. Sales promises goods, Purchase orders goods, Manufacturing transforms goods, Accounting values goods - but Inventory is where the goods actually move. If you understand this chapter, every other "physical" module becomes much easier to configure and to explain.

All examples use **Maple Seating Co.**, our fictional office chair company: it buys seats, wheels and frames, assembles the **Ergo Chair** (variants Black / Grey) and the **Task Stool** in its workshop, stores everything in one warehouse, and sells through quotations, a showroom Point of Sale and an online shop. It also sells an **Assembly service** by the hour.

## What you will learn

- How Odoo models every physical movement as a move of goods **from one location to another**, including "virtual" locations such as Vendors, Customers and Inventory adjustment.
- The building blocks: product types, units and packagings, warehouses, locations, operation types, transfers, stock moves, quants, routes and rules.
- How receipts and deliveries can be done in 1, 2 or 3 steps, and how replenishment (reordering rules, Buy, Manufacture, MTO, dropship) is triggered.
- How to track lots and serial numbers, count stock, scrap damaged goods, and choose putaway and removal strategies.
- Why inventory valuation (periodic vs perpetual, standard vs average vs FIFO cost) matters to accountants, and how landed costs change product cost.
- Which settings change behavior, which client requests are standard, and which need customization.

## The business process

### Goods always move between locations

The single most important idea in Odoo Inventory: **stock is never created or destroyed, it only moves from one location to another**. A *location* is any place where goods can be - a shelf, a warehouse zone, but also abstract places such as "the vendor" or "the customer".

Locations of type **Internal** are physical places you own (for example `WH/Stock`). Everything else is a **virtual** location used as a counterpart so that every movement has a source and a destination:

```
                      Maple Seating Co. warehouse (WH)
  +-----------+      +----------------------------------+      +-------------+
  |  Vendors  | ---> |            WH/Stock              | ---> |  Customers  |
  | (virtual) |      |  (internal - real, counted stock)|      |  (virtual)  |
  +-----------+      +----------------------------------+      +-------------+
     receipt              ^        |        ^      |               delivery
                          |        |        |      |
                          |        v        |      v
                  +------------------+   +---------------------+
                  |    Production    |   | Inventory adjustment|
                  |    (virtual)     |   |   / Scrap (virtual) |
                  +------------------+   +---------------------+
              components go in,           counts that find more stock come
              finished chairs come out    from here; losses and scrap go here
```

Examples for Maple Seating:

| Event | Source location | Destination location |
|---|---|---|
| 200 wheels arrive from a vendor | Vendors | WH/Stock |
| An Ergo Chair is shipped to a business customer | WH/Stock | Customers |
| The workshop builds 10 Task Stools | WH/Stock (components) -> Production, then Production -> WH/Stock (stools) | |
| A count finds 3 extra seats | Inventory adjustment | WH/Stock |
| A frame is broken and thrown away | WH/Stock | Scrap |

"Quantity on hand" for a product is simply the sum of what sits in internal locations. Virtual locations can show negative balances - that is normal: the Vendors location goes negative every time you receive something.

The location type is the field `usage` on `stock.location`, with values Vendor, Virtual (a grouping/parent location that cannot hold stock), Internal, Customer, Inventory Loss, Production and Transit. The defaults created by Odoo are named "Vendors", "Customers", "Inventory adjustment", "Scrap" and "Production".

### From documents to physical moves

```
  Sales Order (SO) ----confirm----> Delivery Order  WH/OUT/00012   (operation type: Delivery Orders)
  Purchase Order (PO) --confirm--> Receipt         WH/IN/00007    (operation type: Receipts)
  Manufacturing Order (MO) ------> component and finished product moves
  Manual need -------------------> Internal transfer WH/INT/00003
```

A **transfer** (also called a *picking*, model `stock.picking`) is the document the warehouse worker handles. It contains one **stock move** (`stock.move`) per product - "move 5 Ergo Chair Black from WH/Stock to Customers". When the worker validates the transfer, the moves are done and the **quants** (`stock.quant`, "this quantity of this product sits in this location, optionally with this lot") are updated.

### Life of a transfer

```
  Draft --Mark as To Do--> Waiting --Reserve--> Ready --Validate--> Done
                             |                   ^
                             +-- Waiting Another Operation (previous step not done yet)
```

- **Reservation**: when a transfer is confirmed, Odoo tries to "reserve" stock - it earmarks specific quants for it so two deliveries do not promise the same chair. A transfer whose goods are all reserved is **Ready**. If stock is missing it stays **Waiting**. The **Reserve** button retries; **Unreserve** (in the action menu) releases.
- **Backorder**: if Maple ships 8 chairs out of 10 ordered, validation asks whether to create a **backorder** - a new transfer for the remaining 2 - or to cancel the rest ("Create Backorder" / "No Backorder").

### Multi-step reception and delivery

By default a warehouse receives and ships in one step. Larger operations add intermediate locations:

```
Reception  1 step:  Vendors -> WH/Stock
           2 steps: Vendors -> WH/Input -> WH/Stock
           3 steps: Vendors -> WH/Input -> WH/Quality Control -> WH/Stock

Delivery   1 step:  WH/Stock -> Customers
           2 steps: WH/Stock -> WH/Output -> Customers                (pick, then deliver)
           3 steps: WH/Stock -> WH/Packing Zone -> WH/Output -> Customers  (pick, pack, deliver)
```

Each arrow becomes a separate transfer with its own operation type (Receipts, Storage, Quality Control, Pick, Pack, Delivery Orders). The later steps are "Waiting Another Operation" until the previous one is done.

### Replenishment: routes and rules

A **route** (`stock.route`) is a recipe for getting goods somewhere; it is made of **rules** (`stock.rule`). A rule says "to get product into location X, pull it from Y" (or buy it, or manufacture it). Typical routes:

- **Buy** (from `purchase_stock`): when stock is needed, create a Request for Quotation to the product's vendor.
- **Manufacture** (from `mrp`): create a Manufacturing Order using the Bill of Materials.
- **Replenish on Order (MTO)**: do not take from stock; create a dedicated replenishment for each demand (make to order). Archived by default.
- **Dropship** (from `stock_dropshipping`): the vendor ships directly to the customer, goods never enter your warehouse.
- **Resupply from another warehouse**: inter-warehouse replenishment.

What triggers the need? Either a demand (a confirmed SO with MTO) or a **reordering rule** (`stock.warehouse.orderpoint`): "keep between Min 50 and Max 200 wheels in WH/Stock". When the forecasted quantity falls below Min, Odoo orders enough to reach Max using the product's route.

```
  Forecast for "Wheel" drops to 40 (< Min 50)
        |
        v
  Reordering rule -> route "Buy" -> RFQ for 160 wheels to the vendor -> Receipt
```

## Key concepts

| Concept | What it means | Where in Odoo (technical model name) |
|---|---|---|
| Product type | Goods, Service or Combo. Only Goods can move in stock | `product.template`, field `type` (`consu`, `service`, `combo`) |
| Track Inventory | Checkbox on Goods: if set, Odoo keeps quantities on hand. If not, goods move but stock is not tracked | `product.template.is_storable` |
| Tracking | With Lots & Serial Numbers enabled, replaces the checkbox: None / By Quantity / By Lots / By Unique Serial Number | `product.template.store_by`, `tracking` |
| Unit of measure | Unit used for stock (e.g. Units, kg). Units are defined relative to a reference unit | `uom.uom`; `product.template.uom_id` |
| Packagings | Extra units for a product (e.g. "Pack of 4") usable on sales | `product.template.uom_ids` (also `uom.uom`) |
| Vendor unit | Unit in which a vendor sells to you, on the vendor price line | `product.supplierinfo.uom_id` |
| Warehouse | A physical site with its locations, operation types and routes | `stock.warehouse` |
| Location | A place goods can be, internal or virtual | `stock.location` (`usage`) |
| Operation type | Kind of transfer (Receipts, Delivery Orders, Internal Transfers, Pick...) with its defaults and sequence | `stock.picking.type` |
| Transfer | Document grouping moves for one operation (receipt, delivery, internal) | `stock.picking` |
| Stock move | Movement of one product quantity from a source to a destination | `stock.move` |
| Move line | Detailed line: exact location, lot, package, done quantity | `stock.move.line` |
| Quant | Quantity of a product in a location (and lot/package) right now | `stock.quant` |
| Reservation | Earmarking quants for a transfer | `stock.quant.reserved_quantity` |
| Backorder | Transfer created for the remaining quantity of a partially done transfer | `stock.picking.backorder_id` |
| Route / Rule | Replenishment recipe and its steps (pull, push, buy, manufacture) | `stock.route`, `stock.rule` |
| Reordering rule | Min/Max rule triggering replenishment | `stock.warehouse.orderpoint` |
| Lot / Serial number | Identifier for a batch or a single unit | `stock.lot` |
| Package | Physical container (box, pallet) holding products | `stock.package`, `stock.package.type` |
| Putaway rule | "When product arrives in X, store it in sublocation Y" | `stock.putaway.rule` |
| Removal strategy | Which stock leaves first: FIFO, LIFO, Closest Location, Least Packages, FEFO | `product.removal` |
| Scrap | Removal of damaged goods to a Scrap location (a stock move flagged as scrap) | `stock.move` with `is_scrap` |
| Landed cost | Extra costs (freight, customs) added to the cost of received goods | `stock.landed.cost` |
| Delivery method | Carrier/shipping method and its pricing | `delivery.carrier` |

## Configuration that changes behavior

All settings below are in **Inventory > Configuration > Settings** unless noted.

| Setting (block) | Technical name | What it does | Enable when |
|---|---|---|---|
| Storage Locations (Warehouse) | `group_stock_multi_locations` (group `stock.group_stock_multi_locations`) | Lets you create sublocations (racks, bins) and shows locations on transfers. Adds **Configuration > Locations** | You want to know *where* in the warehouse things are |
| Multi-Step Routes (Warehouse) | `group_stock_adv_location` (group `stock.group_adv_location`) | Shows reception/delivery steps on the warehouse, **Routes** and **Rules** menus, and routes on products. Automatically enables Storage Locations | 2/3-step flows, custom routes, putaway on many levels |
| Lots & Serial Numbers (Traceability) | `group_stock_production_lot` (group `stock.group_production_lot`) | Adds the Tracking selection on products and lot/serial entry on transfers | Recalls, warranties, regulated goods |
| Expiration Dates (Traceability) | `module_product_expiry` | Installs `product_expiry`: expiration, best before, removal and alert dates on lots; adds FEFO removal | Perishables (glue, foam with shelf life) |
| Display Lots & Serial Numbers on Delivery Slips | `group_lot_on_delivery_slip` | Prints lots on delivery slips | Customers need serials on paperwork |
| Display Lots & Serial Numbers on Invoices (Valuation block, from `stock_account`) | `group_lot_on_invoice` | Prints lots on invoices | Warranty claims by invoice |
| Consignment (Traceability) | `group_stock_tracking_owner` | Stock owned by someone else stored in your warehouse | Vendor-owned stock |
| Packages (Operations) | `group_stock_tracking_lot` | Put products in packages (boxes, pallets); adds Package Types | Pallet/box shipping |
| Batch, Wave & Cluster Transfers (Operations) | `group_stock_picking_batch` | Group transfers into batches for pickers; adds **Operations > Jobs** | Many small orders (eCommerce) |
| Shipping Policy (Operations) | `picking_policy` (company default) | "As soon as possible, with back orders" or "When all products are ready". Also on each SO as Shipping Policy | Customers refuse partial deliveries |
| Annual Inventory Date (Operations) | `annual_inventory_day`, `annual_inventory_month` | Default date of next physical count | Year-end counts |
| Variants (Products) | `group_product_variant` | Product attributes and variants (Black/Grey) | Ergo Chair colors |
| Units of Measure & Packagings (Products) | `group_uom` (group `uom.group_uom`) | Several units and packagings; adds **Configuration > Units & Packagings** | Buy wheels by box of 50, sell by unit |
| Delivery Methods (Shipping) | `module_delivery` | Installs carrier/shipping pricing; with Sales it brings `stock_delivery` | You charge shipping |
| Landed Costs (Valuation, from `stock_account`) | `module_stock_landed_costs` | Installs `stock_landed_costs` | Imported components with freight/customs |
| Dropshipping (Logistics) | `module_stock_dropshipping` | Installs `stock_dropshipping` and the Dropship route | Vendor ships directly to customer |
| Replenish on Order (MTO) (Logistics) | `replenish_on_order` | Unarchives the MTO route | Custom chairs built per order |
| Horizon (Advanced Scheduling) | `horizon_days` | Reordering rules look this many days ahead | Long vendor lead times |
| Barcode Scanner | `module_stock_barcode` | Barcode app **(Enterprise only)** | Scanning in the warehouse |
| Quality | `module_quality_control` | Quality checks **(Enterprise only)** | Inspections at reception |

Other places that change behavior:

- **Warehouse form** (Inventory > Configuration > Warehouses), tab *Warehouse Configuration*: **Incoming Shipments** (`reception_steps`: Receive and Store (1 step) / Receive then Store (2 steps) / Receive, Quality Control, then Store (3 steps)), **Outgoing Shipments** (`delivery_steps`: Deliver (1 step) / Pick then Deliver (2 steps) / Pick, Pack, then Deliver (3 steps)), plus "Buy to resupply" (`buy_to_resupply`), "Manufacture to resupply" (`manufacture_to_resupply`) and **Resupply From** other warehouses (`resupply_wh_ids`). The steps fields need Multi-Step Routes.
- **Operation type** (Inventory > Configuration > Operations Types): **Reservation Method** (`reservation_method`: At Confirmation / Manually / Before scheduled date) and **Create Backorder** (`create_backorder`: Ask / Always / Never).
- **Product category** (Inventory > Configuration > Categories): **Force Removal Strategy** (`removal_strategy_id`), routes (with Multi-Step Routes), **Reserve Packagings** (`packaging_reserve_method`), and an *Accounting* tab (visible to accounting users) with **Inventory Valuation** (`property_valuation`) and **Costing Method** (`property_cost_method`).
- **Location form**: **Removal Strategy** (`removal_strategy_id`) per location.
- **Product form**, *Inventory* tab: routes (Buy, Manufacture, MTO, Dropship checkboxes), traceability, descriptions printed on receipts and delivery orders.

### Inventory valuation (stock_account)

`stock_account` installs automatically when both Inventory and Invoicing/Accounting are installed. It gives stock a monetary value.

- **Costing method** (`property_cost_method` on the category): **Standard Price** (fixed cost you maintain), **Average Cost (AVCO)** (weighted average recalculated at each receipt) or **First In First Out (FIFO)** (each outgoing unit is valued at the cost of the oldest remaining receipt; added by `stock_account`).
- **Inventory valuation** (`property_valuation`): **Periodic (at closing)** - accounting entries for stock are *suggested* in an inventory valuation report at closing time; or **Perpetual (at invoicing)** - an accounting entry valuing inventory is created automatically when products are billed or invoiced. These are the labels and help texts in 20.0; older Odoo versions called this "Manual" vs "Automated" and posted entries at each stock move, so do not reuse old-version tutorials blindly. Company defaults are `res.company.inventory_valuation` and `cost_method`.

Why accountants care: inventory is an asset on the balance sheet, and its cost becomes "cost of goods sold" when sold. The costing method decides the margin on each chair; the valuation mode decides whether the books follow stock automatically or are adjusted at closing. Changing the costing method on a category with stock triggers a revaluation - plan it with the accountant, ideally at a period end.

**Landed costs** (`stock_landed_costs`): products flagged "Is a Landed Cost" (`landed_cost_ok`) - for example "Sea freight" - can be allocated on receipts with a split method (Equal, By Quantity, By Current Cost, By Weight, By Volume). Buttons on the landed cost form: **Compute**, then **Validate**. Menu: Inventory > Operations > Adjustments > Landed Costs.

## Typical client requirements and how to meet them

| # | Maple Seating requirement | Standard Odoo answer | Customization? |
|---|---|---|---|
| 1 | "We must know how many Ergo Chairs Black and Grey we have, separately." | Enable Variants; each variant is a `product.product` with its own stock. Product type Goods, Track Inventory checked. | No |
| 2 | "We buy wheels in boxes of 50 but use them one by one." | Enable Units of Measure & Packagings; stock unit Units, create a unit "Box of 50" relative to Units and use it on the vendor price line (`product.supplierinfo.uom_id`). | No |
| 3 | "Every finished Ergo Chair has a serial number for the 5-year warranty." | Enable Lots & Serial Numbers, Tracking = By Unique Serial Number on the chair; serials entered when the MO or receipt is done; optional printing on delivery slip/invoice. | No |
| 4 | "Never run out of wheels: keep 50 to 200 in stock." | Reordering rule Min 50 / Max 200 with route Buy and a vendor on the Purchase tab; review in Inventory > Operations > Procurement > Replenishment. | No |
| 5 | "Stools are built when stock is low; special-color chairs only when ordered." | Stools: route Manufacture + reordering rule. Special chairs: enable Replenish on Order (MTO), tick MTO + Manufacture on that product. | No |
| 6 | "Inspect incoming seats before they go to stock." | Warehouse Incoming Shipments = 3 steps (Input -> Quality Control -> Stock). Formal checklists need Quality **(Enterprise only)**. | No (checklists: Enterprise) |
| 7 | "Pick for online orders, then pack, then ship." | Outgoing Shipments = Pick, Pack, then Deliver (3 steps); Packages setting; optional batch transfers. | No |
| 8 | "Our big customer refuses partial deliveries." | Shipping Policy "When all products are ready" on the SO (default per company in settings). | No |
| 9 | "Freight and import duties must be in the chair cost." | Landed Costs with AVCO or FIFO costing, allocated by quantity, weight or value. | No |
| 10 | "Count the warehouse twice a year without stopping sales." | Inventory > Operations > Adjustments > Physical Inventory, Request a Count by location, enter Counted, Apply. Counts can be done zone by zone. | No |
| 11 | "Some office desks we resell are shipped directly by the vendor." | Install Dropshipping, tick the Dropship route on those products; SO confirmation creates a PO and a Dropship transfer (Vendors -> Customers). | No |
| 12 | "Block delivery if the customer has unpaid invoices over 60 days." | Not standard in Inventory. Credit limits exist on the accounting side, but blocking pickings by overdue age needs a customization (or a validation rule via Studio, Enterprise only). | Yes |

## Hands-on exercises

Create a demo database with everything used in this chapter:

```bash
./odoo-bin -d consult --with-demo -i stock,sale_management,purchase,mrp,stock_account,stock_landed_costs,product_expiry,stock_dropshipping,stock_delivery
```

(`stock_account`, `sale_stock`, `purchase_stock` and `mrp_account` install automatically with this set; listing `stock_account` is harmless.) Log in as admin. The demo warehouse has code `WH`.

### Exercise 1 - Products and the location model

1. Inventory > Configuration > Settings: enable **Variants**, **Storage Locations** and **Units of Measure & Packagings**. Save.
2. Inventory > Products > Products > New: "Wheel", Product Type **Goods**, check **Track Inventory**. On the Purchase tab add vendor "Wood Corner", price 2.00.
3. Create "Ergo Chair" (Goods, Track Inventory) with attribute Color = Black, Grey (Attributes & Variants tab).
4. Create "Assembly service", Product Type **Service**.
5. Inventory > Configuration > Locations: remove the default filter and look for "Vendors", "Customers", "Inventory adjustment", "Production", "Scrap".

**Expected result:** two Ergo Chair variants exist; the service has no Track Inventory option; you can see the location type of each virtual location (Vendor, Customer, Inventory Loss, Production).

### Exercise 2 - Receipt with backorder

1. Purchase > New RFQ: vendor Wood Corner, 200 Wheel. **Confirm Order**.
2. Click **Receive** (or the Receipt smart button). Note the source location (Vendors) and destination (WH/Stock).
3. Set the received quantity to 150 and click **Validate**. Choose **Create Backorder**.
4. Inventory > Reporting > Moves History: filter on Wheel.

**Expected result:** 150 wheels on hand; a second receipt (backorder) for 50 is Ready; Moves History shows a done move Vendors -> WH/Stock of 150.

### Exercise 3 - Reservation and delivery

1. Sales > New quotation for "Azure Interior": 5 Ergo Chair (Black). Confirm.
2. Open the Delivery smart button: the transfer is Waiting (no chairs in stock).
3. Inventory > Operations > Adjustments > Physical Inventory: add a line for Ergo Chair (Black) in WH/Stock, Counted = 3, click **Apply** (confirm the adjustment reference).
4. Back on the delivery click **Reserve**, then **Validate** with 3, and choose **No Backorder**.

**Expected result:** the count created a move Inventory adjustment -> WH/Stock (3); the delivery moved 3 chairs WH/Stock -> Customers; the SO shows 3 delivered, 2 not delivered and no open backorder.

### Exercise 4 - Two- and three-step flows

1. Settings: enable **Multi-Step Routes**.
2. Inventory > Configuration > Warehouses > WH: Incoming Shipments = Receive then Store (2 steps), Outgoing Shipments = Pick, Pack, then Deliver (3 steps). Save.
3. Receive the 50-wheel backorder from Exercise 2, then look at Inventory > Operations > Transfers > Internal.
4. Sell 10 Wheels and confirm; open the Delivery smart button.

**Expected result:** the receipt goes to WH/Input and a Storage transfer (Input -> Stock) appears; the sale creates Pick, Pack and Delivery transfers, the last two "Waiting Another Operation" until the previous one is validated.

### Exercise 5 - Replenishment and routes

1. On "Wheel", Inventory tab: ensure route **Buy** is checked. Use the Min/Max smart button (or Inventory > Operations > Procurement > Replenishment) to create a rule Min 50, Max 200.
2. Sell enough wheels to drop the forecast below 50.
3. Open Replenishment and click **Order** on the Wheel line.
4. Bonus: create a "Task Stool" with a Bill of Materials (Manufacturing app) using Wheel and a "Frame", tick route **Manufacture**, add a rule Min 5 / Max 10 and order from Replenishment.

**Expected result:** an RFQ to Wood Corner for the quantity needed to reach 200 (forecast-based); for the stool, a Manufacturing Order. Clicking **Produce** on the MO moves components WH/Stock -> Production and stools Production -> WH/Stock.

### Exercise 6 - Lots, expiry and FEFO

1. Settings: enable **Lots & Serial Numbers** and **Expiration Dates**.
2. Create "Seat Foam" (Goods), Tracking **By Lots**, on the Inventory tab check **Expiration Date** and set the expiration delay to 180 days.
3. Category of Seat Foam: Force Removal Strategy = **First Expiry First Out (FEFO)**.
4. Receive two lots (LOT-A, LOT-B) on separate receipts and edit LOT-A's expiration date to be earlier.
5. Create an internal transfer or delivery of Seat Foam and check which lot is reserved.

**Expected result:** LOT-A (earlier expiration) is reserved first. Inventory > Products > Lots / Serial Numbers shows both lots with dates.

### Exercise 7 - Valuation and landed costs

1. Inventory > Configuration > Categories: create "Components", Accounting tab: Costing Method **Average Cost (AVCO)**. Put Wheel in it.
2. Receive 100 wheels at 2.00, then 100 at 3.00 (change the PO price).
3. Inventory > Reporting > Stock: show the Unit Cost and Total Value columns.
4. Create a service "Sea freight" with **Is a Landed Cost** checked (Purchase tab). Inventory > Operations > Adjustments > Landed Costs > New: select the last receipt, add Sea freight 100.00, split By Quantity, **Compute**, **Validate**.

**Expected result:** unit cost becomes 2.50 after the second receipt, then increases by the freight share after the landed cost; Total Value follows.

## Questions clients ask

**"Why is my stock negative?"**
Someone validated a delivery for more than was on hand (Odoo allows it, with warnings). The fix is to count (Physical Inventory) and to train users to reserve before validating. Virtual locations are always "negative" - that is not an error.

**"What is the difference between On Hand and Forecasted?"**
On Hand (`qty_available`) is what is physically in internal locations now. Forecasted (`virtual_available`) adds incoming and subtracts outgoing confirmed moves. Reordering rules use the forecast.

**"Do I need to track inventory for every product?"**
No. Use Goods without Track Inventory for cheap consumables (screws, glue) - they appear on transfers but no stock is kept. Services never move in stock.

**"Can we sell the Assembly service and the chair together?"**
Yes - the service is a separate SO line (Service type). Only the chair creates a delivery. A Combo product is for menu-style choices (mostly Point of Sale / eCommerce), not for stock.

**"Should we use 1, 2 or 3 steps?"**
Use the fewest steps that match reality. Each step is one more transfer to validate. Maple Seating, with one small warehouse, should start with 1-step reception and 1- or 2-step delivery.

**"Can we see where each chair is?"**
Enable Storage Locations and create sublocations (WH/Stock/Rack A). Putaway rules (Inventory > Configuration > Putaway Rules) can suggest where to store on arrival.

**"How do we handle returns?"**
Use the **Return** button on a done delivery; it creates a reverse transfer back to stock, which can then be refunded from Sales/Accounting.

**"Why did Odoo create a purchase order by itself?"**
A reordering rule or an MTO route triggered it. The PO's source document and the Replenishment report explain why. Automatic rules run with the scheduler; manual rules wait for someone to click Order.

**"Will Odoo print shipping labels for our carrier?"**
Delivery Methods give fixed or rule-based shipping prices in Community. Carrier integrations that fetch rates and labels exist as separate connector modules; check which carriers are available for your edition before promising it.

## Common mistakes

| Mistake | Consequence | Avoid it by |
|---|---|---|
| Creating stock items as Goods without Track Inventory | No quantities, no reordering, no valuation | Decide the type and Track Inventory before importing products |
| Importing initial stock by editing quantities without a count date | Wrong valuation and history | Load opening stock with Physical Inventory (with the right cost) at go-live |
| Enabling 3-step delivery "just in case" | Users validate three transfers per order and give up | Start simple, add steps only for a real process |
| Validating deliveries without reserving | Negative stock, wrong availability for other orders | Train on Ready status; keep reservation At Confirmation |
| Changing costing method mid-year without the accountant | Revaluation entries surprise the accountant | Decide costing method during design, change only at period end |
| Forgetting a vendor or route on products with reordering rules | Replenishment shows a warning and nothing is ordered | Check the "Replenishment Information" warning icon |
| Using lots on everything | Every receipt and delivery needs lot entry, slowing operations | Track only where recall/warranty requires it |
| Deleting or renaming virtual locations | Broken counterparts for receipts, counts, scrap | Never touch the default virtual locations; archive custom ones if needed |
| Ignoring units of measure on vendor lines | Ordering 50 boxes instead of 50 units | Set the vendor unit on the vendor price line and test a PO |
| Treating scrap as an inventory adjustment | Losses are not identified as scrap in reports | Use the Scrap action with a scrap reason |

## Self-check

1. When Maple receives 200 wheels, what are the source and destination locations?
   <details><summary>Answer</summary>Source: Vendors (virtual, type Vendor). Destination: WH/Stock (internal), or WH/Input with 2/3-step reception.</details>

2. What is the difference between a stock move and a quant?
   <details><summary>Answer</summary>A stock move (`stock.move`) is a movement of a quantity from one location to another (history/plan). A quant (`stock.quant`) is what is currently in a location, the result of all done moves.</details>

3. Which product field decides whether Odoo keeps quantities on hand?
   <details><summary>Answer</summary>`is_storable`, labelled "Track Inventory", on products of type Goods (`consu`). With Lots & Serial Numbers enabled it appears as the Tracking selection (None / By Quantity / By Lots / By Unique Serial Number).</details>

4. A delivery of 10 chairs is validated with 7. What can happen to the remaining 3?
   <details><summary>Answer</summary>Depending on the operation type's Create Backorder option (Ask / Always / Never): a backorder transfer for 3 is created, or the remaining quantity is cancelled.</details>

5. Which setting must be enabled to see the reception and delivery steps on the warehouse?
   <details><summary>Answer</summary>Multi-Step Routes (`group_stock_adv_location`), which also enables Storage Locations.</details>

6. Describe what a reordering rule Min 50 / Max 200 does.
   <details><summary>Answer</summary>When the forecasted quantity falls below 50, Odoo proposes (manual trigger) or creates (automatic trigger) a replenishment through the product's route (Buy, Manufacture...) for enough quantity to reach 200.</details>

7. What is the difference between the MTO route and a reordering rule?
   <details><summary>Answer</summary>MTO creates a replenishment linked to each specific demand (e.g. one SO), regardless of stock. A reordering rule replenishes stock in general based on forecast levels.</details>

8. Which removal strategy sends the lot expiring soonest first, and which module provides it?
   <details><summary>Answer</summary>First Expiry First Out (FEFO), provided by `product_expiry`.</details>

9. With AVCO, Maple receives 100 wheels at 2.00 and 100 at 3.00. What is the unit cost?
   <details><summary>Answer</summary>2.50 (weighted average). With FIFO the first 100 sold would be valued at 2.00, the next 100 at 3.00. With Standard Price, the cost stays whatever is set on the product.</details>

10. What is the difference between Periodic and Perpetual valuation in 20.0?
    <details><summary>Answer</summary>Periodic (at closing): stock accounting entries are suggested in the inventory valuation report at closing. Perpetual (at invoicing): an entry valuing inventory is created automatically when products are billed or invoiced.</details>

## Further practice

- Redo Exercise 4 with 3-step reception and follow a receipt through Input, Quality Control and Stock.
- Create a second warehouse "Showroom" and set it to be resupplied from WH (Resupply From); create a reordering rule in the showroom and observe the inter-warehouse transfer.
- Configure a putaway rule: "When product arrives in WH/Stock, store Wheels to WH/Stock/Shelf 1". Receive wheels and check the destination.
- Scrap a damaged Frame from a receipt (action menu > Scrap) and find it in Inventory > Operations > Adjustments > Scrap.
- Explore Inventory > Reporting: Stock, Moves History, Moves Analysis; with debug mode, Valuation Adjustments.
- Read the Inventory and Manufacturing sections of the official documentation: https://www.odoo.com/documentation/master/applications.html
- Take the free Inventory courses on Odoo eLearning: https://www.odoo.com/slides
