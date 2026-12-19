---
title: "06 - Manufacturing"
---

# 06 - Manufacturing

> Consultant Path, chapter 6 of 11. Previous: [05 - Accounting and Invoicing](05-accounting.md). Next: [07 - Other Apps](07-other-apps.md). Back to the [learning path](README.md).

This chapter covers the **Manufacturing** app (technical module `mrp`, short for "Material Requirements Planning"), its bridges to Sales, Purchase and Accounting, and gives short overviews of the **Repair** and **Maintenance** apps. Every example uses our fictional company, **Maple Seating Co.**, which builds office chairs in its own workshop.

All labels, menus and fields below were checked against the Odoo 20.0 Community source code in this repository. Features that are not in this repository are marked **(Enterprise only)**.

---

## What you will learn

- What a **bill of materials** (BoM) is, and the difference between a manufactured product, a **kit** and a **subcontracted** product.
- How a **manufacturing order** (MO) moves from Draft to Done, and what happens to stock at each step.
- Why components "disappear" into a virtual **Production** location, and how the finished chair comes out of it.
- How **work centers**, **operations** and **work orders** add time tracking and capacity planning.
- How Odoo decides to manufacture automatically (the **Manufacture** route, reordering rules, make to order).
- How the cost of a manufactured chair is computed (components plus work center time).
- How to handle lots and serial numbers, scrap, unbuild and subcontracting.
- What the Repair and Maintenance apps are for, and when to propose them.

---

## The business process

Maple Seating buys parts (seat, backrest, wheels, frame, gas lift) and assembles them into an **Ergo Chair** on its **Assembly Bench**. In ERP language:

- A **component** (also called raw material) is something consumed during production: the seat, the 5 wheels.
- The **finished product** is what comes out: the Ergo Chair.
- The **bill of materials** is the recipe: "to make 1 Ergo Chair Black, take 1 black seat, 1 black backrest, 5 wheels, 1 frame, 1 gas lift".
- A **manufacturing order** is one instruction to execute the recipe: "make 10 Ergo Chairs Black by Friday".

### How stock moves in a manufacturing order

Odoo never "edits" stock quantities directly: everything is a **stock move** from one location to another (see [chapter 04](04-inventory.md)). Manufacturing uses a special **virtual location** called **Production**. A virtual location is not a real shelf, it is an accounting trick: stock that goes in is consumed, stock that comes out is created.

```
            COMPONENTS                                  FINISHED PRODUCT
  +------------------------+                       +------------------------+
  | WH/Stock               |                       | WH/Stock               |
  |  1 seat, 1 backrest,   |   component moves     |                        |
  |  5 wheels, 1 frame,    | ------------------->  |                        |
  |  1 gas lift            |        |              |   +1 Ergo Chair Black  |
  +------------------------+        v              +------------------------+
                          +--------------------+             ^
                          |  Production        |             |
                          |  (virtual location)| ------------+
                          |  parts are used up |   finished product move
                          +--------------------+
```

When the MO is marked as done, the components' quantity on hand goes down and the chair's quantity on hand goes up, in a single step.

### The life of a manufacturing order

```
 Draft ---> Confirmed ---> In Progress ---> (To Close) ---> Done
   |            |               |                             |
   |  "Confirm" |  components   |  "Start", or work           |  "Produce":
   |            |  reserved     |  orders started, or         |  components consumed,
   |            |  (readiness   |  quantities entered         |  chair added to stock
   |            |   Waiting /   |                             |
   |            |   Ready)      |                             |
   +------------+---------------+---------- Cancel -----------+
```

- **Draft**: the MO is being prepared; nothing is reserved.
- **Confirmed**: Odoo creates the component moves, tries to **reserve** the components (set them aside so no one else uses them), and triggers purchases or sub-MOs if parts are missing. The **MO Readiness** shows *Waiting* or *Ready*.
- **In Progress**: production has started.
- **To Close**: only when work orders are used; all work orders are finished but the MO is not closed yet.
- **Done**: stock has moved; the MO is locked.

### Picking components: 1, 2 or 3 steps

Small workshops take parts directly from stock. Larger ones first bring parts to a production area, then put finished goods away.

```
1 step:   WH/Stock --------------------------> [MO] --------------------------> WH/Stock
2 steps:  WH/Stock --pick--> Pre-Production -> [MO] --------------------------> WH/Stock
3 steps:  WH/Stock --pick--> Pre-Production -> [MO] -> Post-Production --store-> WH/Stock
```

---

## Key concepts

| Concept | What it means | Where in Odoo (technical model) |
| --- | --- | --- |
| Bill of materials (BoM) | Recipe: components and quantities to produce a given quantity of a product | Manufacturing > Products > Bills of Materials (`mrp.bom`) |
| BoM line | One component and its quantity, optionally only for some variants | Components tab of the BoM (`mrp.bom.line`) |
| By-product | A secondary output of production (A + B -> C + D) | By-products tab, needs the By-Products setting (`mrp.bom.byproduct`) |
| BoM Type | *Manufacture this product*, *Kit*, or *Subcontracting* (with `mrp_subcontracting`) | Field `type` on `mrp.bom` (`normal`, `phantom`, `subcontract`) |
| Manufacturing order (MO) | Instruction to produce a quantity of a product with a given BoM | Manufacturing > Operations > Manufacturing Orders (`mrp.production`) |
| Work center | A place, machine or team where work happens, with working hours and an hourly cost | Manufacturing > Configuration > Work Centers (`mrp.workcenter`) |
| Operation | One step of the BoM's routing, done at a work center, with a default duration | Operations tab of the BoM; Configuration > Operations (`mrp.routing.workcenter`) |
| Work order | One operation for one MO, with real time tracking | Manufacturing > Operations > Work Orders (`mrp.workorder`) |
| Time log | Start/stop records of work on a work order | `mrp.workcenter.productivity` |
| Production location | Virtual location where components are consumed and finished goods are created | `stock.location` with usage `production` |
| Unbuild order | Reverse of an MO: dismantle a finished product back into components | Manufacturing > Operations > Unbuild Orders (`mrp.unbuild`) |
| Scrap | Removing damaged goods from stock into a scrap location | Manufacturing > Operations > Scrap (`stock.scrap`) |
| Lot / serial number | Batch or unique identifier for traceability | Manufacturing > Products > Lots/Serial Numbers (`stock.lot`) |
| Manufacture route | Warehouse route whose rule creates MOs when stock is needed | `stock.route` / `stock.rule` with action `manufacture` |
| Repair order | Fixing a customer's or own product, consuming parts | Repairs > Orders (`repair.order`) |
| Maintenance request | Corrective or preventive work on internal equipment | Maintenance > Maintenance > Maintenance Requests (`maintenance.request`) |

---

## Configuration that changes behavior

### Manufacturing settings (Manufacturing > Configuration > Settings)

| Setting (label) | Technical name | Effect |
| --- | --- | --- |
| Work Orders | `group_mrp_routings` | Enables work centers, operations on BoMs, work orders and time tracking. Without it, an MO is one single step. |
| Subcontracting | `module_mrp_subcontracting` | Installs `mrp_subcontracting`; adds the BoM type *Subcontracting*. |
| Unlock Manufacturing Orders | `group_unlocked_by_default` | Lets users change quantities to consume on a confirmed MO without unlocking it first. |
| By-Products | `group_mrp_byproducts` | Adds the By-products tab on BoMs and MOs. |
| Barcode, Quality, Master Production Schedule | `module_stock_barcode`, `module_quality_control`, `module_mrp_mps` | Shown as upgrade options: **(Enterprise only)**. |

### Inventory settings that matter for manufacturing (Inventory > Configuration > Settings)

| Setting | Technical name | Effect |
| --- | --- | --- |
| Variants | `group_product_variant` | Needed to have a BoM per variant or the column *Apply on Variants* on BoM lines. |
| Lots & Serial Numbers | `group_stock_production_lot` | Allows the product field *Tracking* (By Lots / By Unique Serial Number). |
| Multi-Step Routes | `group_stock_adv_location` | Shows the warehouse *Manufacture* option (1/2/3 steps). |
| Replenish on Order (MTO) | `replenish_on_order` | Activates the *Replenish on Order (MTO)* route (`stock.route_warehouse0_mto`). |

### Warehouse (Inventory > Configuration > Warehouses)

- **Manufacture to Resupply** (`manufacture_to_resupply`, on by default): the warehouse may manufacture.
- **Manufacture** (`manufacture_steps`): *Manufacture (1 step)* (`mrp_one_step`), *Pick components then manufacture (2 steps)* (`pbm`), *Pick components, manufacture, then store products (3 steps)* (`pbm_sam`). 2 and 3 steps create the *Pre-Production* and *Post-Production* locations.

### On the BoM (`mrp.bom`)

| Field | Technical name | Effect |
| --- | --- | --- |
| Product / Product Variant | `product_tmpl_id`, `product_id` | A BoM with a variant only applies to that variant (e.g. Ergo Chair Black). |
| Quantity | `product_qty` | The BoM describes components for this quantity (e.g. 1 chair, or 10 stools). |
| BoM Type | `type` | Manufacture / Kit / Subcontracting (see below). |
| Apply on Variants (line) | `bom_product_template_attribute_value_ids` | Use one BoM for all colors, with color-specific lines. |
| Consumed in Operation (line) | `operation_id` | Which work order consumes the component. |
| Manufacturing Readiness | `ready_to_produce` | MO is *Ready* when all components are available, or when components for the first operation are. |
| Manufacturing Lead Time | `produce_delay` | Days needed to produce; used to schedule MOs. |
| Days to prepare | `days_to_prepare_mo` | Create and confirm MOs this many days earlier to have time to get components. |
| Batch Size | `enable_batch_size`, `batch_size` | Automatically generated MOs are split into this size. |
| Cost Share (%) (by-product) | `cost_share` | Part of the production cost given to a by-product. |

### On the operation and work center

- Operation: **Work Center**, **Duration Computation** (`time_mode`: *Fixed* or *Computed* from past work orders), **Manual Duration** in minutes (`time_cycle_manual`), **Cost based on** (`cost_mode`: *Actual time* or *Theoretical time*).
- Work center: **Working Hours** (`resource_calendar_id`), **Time Efficiency** (`time_efficiency`), **Cost per hour** (`costs_hour`), **Setup Time** / **Cleanup Time** (`time_start`, `time_stop`), **OEE Target** (`oee_target`, Overall Equipment Effectiveness, a productivity ratio).

### The three BoM types

| BoM type | Label | What happens | Chair example |
| --- | --- | --- | --- |
| `normal` | Manufacture this product | MOs consume components and produce a stocked product. | Ergo Chair assembled in the workshop. |
| `phantom` | Kit | No MO and no stock of the kit itself: when you sell or deliver it, Odoo moves the components instead. | "Spare Wheel Set" = 5 wheels sold as one item. |
| `subcontract` | Subcontracting | You buy the finished product from a subcontractor who uses your components. | Task Stool assembled by a partner workshop. |

### How Odoo decides to manufacture (20.0 behavior)

In 20.0 the **Manufacture** route is a **warehouse** route, not a product route (`product_selectable` is False in `mrp/data/mrp_data.xml`). A product is replenished by manufacturing as soon as it has a BoM of type *Manufacture this product* and its warehouse has *Manufacture to Resupply* (see `_filter_warehouse_routes` in `mrp/models/stock_rule.py`). In the same way, *Buy* applies when the product has a vendor. If a product has both, the route with the lower sequence wins: Manufacture (5) before Buy (10).

- **Make to stock**: a **reordering rule** (Inventory > Operations > Procurement > Replenishment) such as "min 5, max 20 Ergo Chairs Black" creates MOs when stock falls below 5.
- **Make to order (MTO)**: tick the route *Replenish on Order (MTO)* on the product (Inventory tab, Routes). Each confirmed sales order line then creates its own MO, linked to the sale.

---

## Typical client requirements and how to meet them

| # | Requirement (Maple Seating says...) | Standard answer | Customization? |
| --- | --- | --- | --- |
| 1 | "Black and grey chairs share 90% of parts; we don't want two recipes." | One BoM on the *Ergo Chair* template; color-specific lines (seat, backrest) use *Apply on Variants*. | No |
| 2 | "We only build a chair when a customer orders it." | Enable *Replenish on Order (MTO)*, set the route on the product; the BoM triggers Manufacture. SO shows a *Manufacturing* smart button (`sale_mrp`). | No |
| 3 | "Keep 10 stools in stock at all times." | Reordering rule min/max on the Task Stool. | No |
| 4 | "We want to know how long assembly really takes and what it costs." | Enable *Work Orders*, create work center *Assembly Bench* with *Cost per hour*, add operations to the BoM, start/stop work orders. | No |
| 5 | "Each chair needs a serial number for warranty." | Enable *Lots & Serial Numbers*, set *Tracking* to *By Unique Serial Number* on the chair; generate serials on the MO. | No |
| 6 | "The stool is assembled by a partner; we send them the parts." | Install Subcontracting, BoM type *Subcontracting* with the partner in *Subcontractors*, vendor price on the product; components resupplied with *Resupply Subcontractor on Order*. | No |
| 7 | "We sell a 'Wheel Set' but stock only single wheels." | Kit BoM. Delivery shows the 5 wheels. | No |
| 8 | "Workers must scan parts on a tablet at the bench, with quality checks." | Shop Floor and Quality apps **(Enterprise only)**. In Community, work orders are processed from the back-end list. | Enterprise or custom |
| 9 | "Plan production on a Gantt chart against forecasts." | Gantt views and MPS **(Enterprise only)**; Community offers calendar views, the *Plan* button and reordering rules. | Enterprise |
| 10 | "Engineering changes to BoMs need approval and versioning." | PLM / ECO **(Enterprise only)**. In Community, archive the old BoM and create a new one. | Enterprise or custom |

---

## Hands-on exercises

Start a fresh demo database with Manufacturing, Sales, Purchase, Subcontracting, Repair and Maintenance:

```bash
./odoo-bin -d consult --with-demo -i sale_management,purchase,mrp,mrp_subcontracting,repair,maintenance
```

The bridge modules `sale_stock`, `purchase_stock`, `stock_account`, `sale_mrp`, `purchase_mrp`, `mrp_account`, `mrp_subcontracting_account` and `mrp_subcontracting_purchase` are installed automatically (`auto_install`). Log in as `admin` / `admin`. The demo data contains its own products; we create Maple Seating records next to them.

### Exercise 1 - Products and a variant-aware BoM

1. Inventory > Configuration > Settings: enable **Variants**. Save.
2. Create components as products (type *Goods*, *Track Inventory* ticked): "Seat Black", "Seat Grey", "Backrest Black", "Backrest Grey", "Wheel", "Frame", "Gas Lift". Set a **Cost** on each (e.g. 20, 20, 15, 15, 2, 30, 10).
3. Create product "Ergo Chair" (Goods, Track Inventory) with an attribute *Color* = Black, Grey (Attributes & Variants tab).
4. Manufacturing > Products > Bills of Materials > New. Product: Ergo Chair, Quantity 1, BoM Type *Manufacture this product*.
5. Components: Seat Black (Apply on Variants: Black), Seat Grey (Grey), Backrest Black (Black), Backrest Grey (Grey), Wheel x5, Frame x1, Gas Lift x1 (no variant restriction).
6. Click the **BoM Overview** smart button and switch the variant.

**Expected result:** the overview for Black lists Seat Black and Backrest Black plus the 3 shared parts; Grey lists the grey parts. One BoM, two recipes.

### Exercise 2 - A manufacturing order from Draft to Done

1. Give yourself stock: open each component, use the on-hand quantity to set 20 units (or do an inventory adjustment, [chapter 04](04-inventory.md)). Leave Seat Grey at 0.
2. Manufacturing > Operations > Manufacturing Orders > New. Product: Ergo Chair (Black), Quantity 2. Click **Confirm**.
3. Look at the Components tab (*To Consume*, *Consumed*) and the MO Readiness.
4. Click **Produce**.
5. Repeat with Ergo Chair (Grey).

**Expected result:** the Black MO is *Done*; Ergo Chair Black on hand is 2, Wheels went from 20 to 10. Click the **Product Moves** smart button on the done MO: components go from WH/Stock to Production, the chair from Production to WH/Stock. The Grey MO stays *Waiting* because Seat Grey is missing.

### Exercise 3 - Work center, operations and cost

1. Manufacturing > Configuration > Settings: enable **Work Orders**.
2. Manufacturing > Configuration > Work Centers > New: "Assembly Bench", Cost per hour 60.
3. Open the Ergo Chair BoM > Operations tab: add "Assemble base" (Assembly Bench, 20 minutes) and "Mount seat" (Assembly Bench, 10 minutes).
4. On the Ergo Chair product (Black variant), click **Compute Price from BoM**.
5. Create and confirm an MO for 1 Ergo Chair Black. In the Work Orders tab, start and finish each work order (play / Done buttons), then click **Produce**.
6. Open the MO **Overview** smart button.

**Expected result:** cost from BoM = components (20 + 15 + 5x2 + 30 + 10 = 85) + 30 minutes x 60/h = 30, so 115. The Overview compares expected and real cost; real time comes from your time logs.

### Exercise 4 - Make to order from a sales order

1. Inventory settings: enable **Replenish on Order (MTO)**.
2. Ergo Chair product > Inventory tab > Routes: tick *Replenish on Order (MTO)*.
3. Sales > create a quotation for any customer: 3 Ergo Chair Black. Confirm.

**Expected result:** the sales order shows a **Manufacturing** smart button opening a new MO for 3 chairs; the MO shows a **Sale** smart button. After producing it, the delivery becomes ready.

### Exercise 5 - Kit and serial numbers

1. Create product "Wheel Set" and a BoM of type **Kit**: 5 Wheels.
2. Sell 2 Wheel Sets and open the delivery.
3. Inventory settings: enable **Lots & Serial Numbers**. On "Task Stool" (create it with a simple BoM: 1 Seat Black, 1 Frame, 1 Gas Lift) set *Tracking* to *By Unique Serial Number*.
4. Create an MO for 3 Task Stools, Confirm, click **Generate Serial Numbers**, then **Produce**.

**Expected result:** the delivery lists 10 Wheels, not "Wheel Set". The stool MO creates 3 serial numbers, visible under Manufacturing > Products > Lots/Serial Numbers with full traceability.

### Exercise 6 - Subcontracting, scrap and unbuild

1. Create a vendor "Oak Workshop" and a new untracked product "Task Stool (outsourced)" (to keep it separate from the serial-tracked stool of Exercise 5). Create a BoM for it with BoM Type **Subcontracting**, Subcontractors: Oak Workshop, components 1 Seat Black, 1 Frame, 1 Gas Lift.
2. On that product, Purchase tab: add Oak Workshop as vendor with price 25 (the assembly fee).
3. Create a purchase order to Oak Workshop for 2 units, confirm and validate the receipt.
4. Open a done Ergo Chair MO, Actions (gear) menu > **Unbuild**, unbuild 1 chair. Then Actions > **Scrap** to scrap 1 Wheel.

**Expected result:** receiving the stools consumes the components from the subcontracting location (on the receipt, components can be registered). The unbuild order puts the chair's components back in stock; the scrap moves 1 Wheel to the Scrap location.

---

## Questions clients ask

**Do we need the Manufacturing app if we only assemble kits?**
No. A Kit BoM is enough. Note that kits still require the `mrp` module, because BoMs live there; you simply never create MOs.

**What if we used 6 wheels instead of 5?**
Change the *Consumed* quantity on the MO before producing. Odoo shows a **Consumption Warning** with *Confirm*, *Update Quantities & Validate* or *Discard*. Real consumption is what moves stock and cost.

**We made only 8 of the 10 planned chairs today. What happens?**
Set the quantity being produced to 8 and click Produce. Odoo proposes to **Create Backorder** (a new MO for the remaining 2) or close the production.

**How is the chair's cost calculated?**
With `mrp_account`: real cost of consumed components + work order time x work center *Cost per hour* + any extra unit cost. If the product's costing method is *Standard Price*, stock is valued at the product's cost (update it with *Compute Price from BoM*); with *Average Cost (AVCO)* or *FIFO*, the MO's real cost becomes the chair's value. Accounting entries are created when valuation is perpetual (chapter 05).

**Can we see which component batch went into which chair?**
Yes, if components and chairs are tracked by lots/serials. The lot form and the traceability report show upstream and downstream moves.

**Can the subcontractor see the orders?**
`mrp_subcontracting` provides a portal entry for subcontracted manufacturing orders, so a subcontractor with portal access can record production.

**Can we plan capacity of our Assembly Bench?**
With Work Orders enabled, the *Plan* button schedules work orders on the work center's working hours. Visual Gantt planning is **(Enterprise only)**.

---

## Common mistakes

| Mistake | Consequence | Fix |
| --- | --- | --- |
| Creating one BoM per variant and also a template BoM | Odoo picks an unexpected BoM | Prefer one template BoM with *Apply on Variants* lines, or clearly one BoM per variant |
| Components not tracked in inventory | Stock never decreases; no shortage warnings | Tick *Track Inventory* on components |
| Using Kit when you need finished stock | Chair has no quantity on hand; you can't produce in advance | Use *Manufacture this product* |
| Forgetting the work center cost | Manufactured cost = components only | Set *Cost per hour* on the work center |
| Expecting MTO without the MTO route | SO is delivered from stock or waits; no MO linked | Activate and set *Replenish on Order (MTO)* |
| Product has a vendor and a BoM but client wants to buy it | Odoo manufactures (Manufacture has priority) | Remove the BoM, archive it, or adjust routes/rules |
| Editing quantities on done MOs | Inconsistent stock and cost | Use Unbuild or a new MO; MOs are locked once done |
| Promising Shop Floor, Quality, MPS or PLM on Community | Scope gap discovered late | Check the edition early; these are **(Enterprise only)** |

---

## Self-check

1. Where do components go when an MO is done, and where does the finished product come from?
   <details><summary>Answer</summary>Components move from stock to the virtual <b>Production</b> location (consumed); the finished product moves from Production into stock.</details>

2. What is the difference between a *Kit* BoM and a *Manufacture this product* BoM?
   <details><summary>Answer</summary>A kit has no MO and no stock of its own: selling it moves its components. A manufactured product is produced through MOs and stocked as a product.</details>

3. How do you make the grey seat appear only in the Grey chair's recipe?
   <details><summary>Answer</summary>Enable Variants and set <i>Apply on Variants</i> = Grey on that BoM line (field <code>bom_product_template_attribute_value_ids</code>).</details>

4. Which setting must be enabled to use work centers and work orders?
   <details><summary>Answer</summary>Manufacturing settings, <b>Work Orders</b> (<code>group_mrp_routings</code>).</details>

5. In Odoo 20.0, what makes a product be replenished by manufacturing?
   <details><summary>Answer</summary>Having a BoM of type <i>Manufacture this product</i> in a warehouse with <i>Manufacture to Resupply</i>. The Manufacture route is a warehouse route; a reordering rule or MTO then triggers the MO.</details>

6. Name the components of a manufactured product's cost with <code>mrp_account</code>.
   <details><summary>Answer</summary>Consumed component costs + work order duration x work center cost per hour + extra unit cost (minus any by-product cost share).</details>

7. What does the 3-step manufacturing option add compared to 1 step?
   <details><summary>Answer</summary>A picking from stock to <i>Pre-Production</i> before the MO, and a transfer from <i>Post-Production</i> back to stock after it.</details>

8. A client wants a partner to assemble stools with Maple Seating's parts. Which module and BoM type?
   <details><summary>Answer</summary><code>mrp_subcontracting</code> with BoM type <i>Subcontracting</i>, the partner in <i>Subcontractors</i>, and a vendor price on the product.</details>

---

## Repair and Maintenance in brief

### Repair (`repair`)

The **Repair** app (menu *Repairs*, model `repair.order`) handles fixing a product, usually a customer's. Example: a customer brings back an Ergo Chair with a broken gas lift.

- A repair order has states *New*, *Confirmed*, *Done*, *Cancelled*; buttons *Confirm Repair*, *End Repair*, *Quote*, *Invoice*.
- Parts lines have a type *Add*, *Remove* or *Recycle* (new gas lift added, broken one removed), and they move stock.
- *Under Warranty* marks the repair as free; otherwise *Quote* creates a sales order (Repair depends on `sale_management`) used for invoicing.
- The product's lot/serial number links the repair to the original sale.
- Bridges exist: `mrp_repair`, `purchase_repair`, `pos_repair`.

### Maintenance (`maintenance`)

The **Maintenance** app looks after **your own equipment**, not customers' products. Example: the pneumatic screwdriver on the Assembly Bench.

- **Equipment** (`maintenance.equipment`) records machines and tools, by category and team.
- **Maintenance Requests** (`maintenance.request`) are *Corrective* (something broke) or *Preventive* (scheduled), and can be *Recurrent* (*Repeat Every* n days/weeks/...).
- Requests move through stages: *New Request*, *In Progress*, *Repaired*, *Scrap*.
- Menus: Maintenance > Maintenance > Maintenance Requests; Maintenance > Equipment; Configuration > Maintenance Teams, Equipment Categories.
- Linking equipment to work centers and blocking work orders during maintenance needs `mrp_maintenance` **(Enterprise only)**.

**Rule of thumb:** customer's broken chair = Repair; our broken machine = Maintenance.

---

## Further practice

- Odoo documentation, Manufacturing, Repair and Maintenance sections: https://www.odoo.com/documentation/master/applications.html
- Odoo eLearning courses on Manufacturing: https://www.odoo.com/slides
- Extend the exercises: add a by-product (enable *By-Products*, e.g. "Packaging foam" recovered at assembly with a cost share of 2%), switch the warehouse to 3-step manufacturing and follow the extra transfers, then set a reordering rule on Task Stool and run the scheduler.
- Read the code for the key flows: `addons/mrp/models/mrp_production.py` (`action_confirm`, `button_mark_done`), `addons/mrp/models/stock_rule.py` (`_run_manufacture`), `addons/mrp_account/models/mrp_production.py` (`_cal_price`).
- Next chapter: [07 - Other Apps](07-other-apps.md).
