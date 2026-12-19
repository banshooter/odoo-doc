---
title: "10 - Technical Primer for Consultants"
---

# 10 - Technical Primer for Consultants

> Consultant Path, chapter 10 of 11. Previous: [09 - Implementation Methodology](09-implementation-methodology.md).
> Next: [11 - Capstone Project](11-capstone-project.md). Back to the [learning path](README.md).

## What you will learn

- Why a functional consultant needs basic technical literacy, even without coding.
- How business concepts map to code: modules, models, fields, views.
- How to explore data from the Odoo shell.
- How a small custom module is built, so you can write precise specifications for developers.
- When customization is justified, and how to specify it.

## 1. Why a consultant needs this

You do not need to be a developer. But you will regularly:

- decide whether a requirement needs a developer (see the decision guide in [chapter 08](08-configuration-toolkit.md));
- write a **specification** a developer can implement without guessing;
- read error messages and logs during testing;
- estimate the upgrade cost of a customization.

Understanding the basics below makes you much better at all four. Developers
will also trust your specifications more.

## 2. How business ideas become code

If you know any web framework (Django, Rails, Laravel, Express + ORM), most
of this will feel familiar.

| Odoo term | Programmer analogy | Example |
| --- | --- | --- |
| **Module** (addon) | A plugin / package | `addons/sale/`, `addons/stock/` |
| **Model** | A class mapped to a table (ORM) | `class SaleOrder(models.Model): _name = 'sale.order'` -> table `sale_order` |
| **Record** | One row / one object | the sales order *S00042* |
| **Recordset** | A list of records you can act on all at once | `orders = env['sale.order'].search([...])` |
| **Field** | A column / attribute | `partner_id = fields.Many2one('res.partner')` |
| **Many2one / One2many / Many2many** | Foreign key / reverse FK / join table | order -> customer, order -> lines, product <-> tags |
| **Domain** | A `WHERE` clause written as a Python list | `[('state', '=', 'sale'), ('amount_total', '>', 1000)]` |
| **View** | A UI template described in XML | form view, list view, kanban, search |
| **Action** | "What happens when you click": open a list, run code... | `ir.actions.act_window` |
| **Menu** | An entry in the app menu that triggers an action | `<menuitem .../>` |
| **XML id** | A stable name for a record shipped by a module | `base.main_company`, `sale.action_orders` |
| **Inheritance** (`_inherit`) | Monkey-patching a class *properly*: add fields or override methods of another module's model | `sale_stock` adds delivery info to `sale.order` |
| **Environment** (`env`) | The current user, language, company and DB cursor | `self.env.user`, `self.env['res.partner']` |

The single most important idea: **modules extend each other**. The `sale`
module defines `sale.order`. The `sale_stock` module *inherits* it and adds
"create a delivery when confirmed". The `sale_management` module adds
quotation templates. In the database there is still only one `sale_order`
table and one `SaleOrder` class, assembled from all installed modules.
That is why reading Odoo code often means jumping between modules.

A tiny taste of the ORM:

```python
from odoo import Command

partners = env['res.partner'].search([('is_company', '=', True)], limit=5)
for partner in partners:
    print(partner.name, partner.country_id.name)   # follow a Many2one like an attribute

order = env['sale.order'].create({
    'partner_id': partners[0].id,
    'order_line': [Command.create({'product_id': 1, 'product_uom_qty': 3})],
})
order.action_confirm()                              # business methods live on the model
```

## 3. Exercise: talk to Odoo from Python

The **Odoo shell** is a Python prompt connected to your database, with `env`
(and `self` = the admin user) ready to use. It is the fastest way to learn the ORM.

```sh
./odoo-bin shell -d consult
```

Try these one at a time and look at the results:

```python
>>> env.user.name
>>> orders = env['sale.order'].search([], order='id desc', limit=3)
>>> orders.mapped('name')
>>> order = orders[0]
>>> order.partner_id.name, order.amount_total, order.state
>>> for line in order.order_line:
...     print(line.product_id.display_name, line.product_uom_qty, line.qty_delivered)
>>> order.picking_ids          # deliveries (field added by sale_stock)
>>> order.invoice_ids          # invoices (field added by sale)

>>> env['stock.quant'].search([('product_id', '=', order.order_line[0].product_id.id)]).mapped(
...     lambda q: (q.location_id.complete_name, q.quantity))

>>> env['res.partner'].search_count([('customer_rank', '>', 0)])
```

Changes made in the shell are **not saved** unless you call
`env.cr.commit()`. That is good for experiments: quit with `Ctrl+D` and
nothing changed.

Find where a field comes from:

```sh
grep -rn "qty_delivered = fields" addons/
```

## 4. Exercise: build your first module

Goal: a tiny **Equipment Loan** app that tracks which contact borrowed which
laptop or projector. You will create a new model, its screens, a menu, access
rights, and you will **extend** the existing Contact form.

### Where to put it

Never put your own code inside `addons/` of this repository. Create a
separate folder next to it:

```
~/odoo-dev/
  odoo/                    <- this repository
  my-addons/
    equipment_loan/        <- your module
```

### The files

A complete copy of this module, test included, is in `doc/onboarding/examples/equipment_loan/`.
You can copy that folder into `my-addons/` instead of typing the files.

```
equipment_loan/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── office_equipment.py
│   └── res_partner.py
├── security/
│   └── ir.access.csv
└── views/
    ├── office_equipment_views.xml
    ├── res_partner_views.xml
    └── equipment_loan_menus.xml
```

> `./odoo-bin scaffold equipment_loan ../my-addons` generates a skeleton, but
> its security file still uses the old `ir.model.access.csv` format, which
> this version replaced. Use the files below instead.

**`__manifest__.py`** - the module's ID card. `depends` lists modules that
must be installed first; `data` lists the files to load, **in order**.

```python
{
    'name': "Equipment Loan",
    'version': '1.0',
    'summary': "Track which contact borrowed which piece of office equipment",
    'depends': ['base'],
    'data': [
        'security/ir.access.csv',
        'views/office_equipment_views.xml',
        'views/res_partner_views.xml',
        'views/equipment_loan_menus.xml',
    ],
    'application': True,
    'license': 'LGPL-3',
}
```

**`__init__.py`** and **`models/__init__.py`** - plain Python imports so the
model files get loaded.

```python
# equipment_loan/__init__.py
from . import models
```

```python
# equipment_loan/models/__init__.py
from . import office_equipment
from . import res_partner
```

**`models/office_equipment.py`** - a **new model**. Each field becomes a
column in table `office_equipment`, created automatically.

```python
from odoo import api, fields, models
from odoo.exceptions import UserError


class OfficeEquipment(models.Model):
    _name = 'office.equipment'
    _description = "Office Equipment"
    _order = 'name, id'

    name = fields.Char(required=True)
    serial_number = fields.Char()
    purchase_price = fields.Float()
    state = fields.Selection(
        [('available', "Available"), ('lent', "Lent")],
        default='available',
        required=True,
    )
    borrower_id = fields.Many2one('res.partner', string="Borrower")
    loan_date = fields.Date()
    days_on_loan = fields.Integer(compute='_compute_days_on_loan')

    @api.depends('loan_date')
    def _compute_days_on_loan(self):
        today = fields.Date.context_today(self)
        for equipment in self:
            if equipment.loan_date:
                equipment.days_on_loan = (today - equipment.loan_date).days
            else:
                equipment.days_on_loan = 0

    def action_lend(self):
        for equipment in self:
            if not equipment.borrower_id:
                raise UserError(self.env._("Choose a borrower before lending %s.", equipment.name))
        self.write({'state': 'lent', 'loan_date': fields.Date.context_today(self)})

    def action_return(self):
        self.write({'state': 'available', 'borrower_id': False, 'loan_date': False})
```

Things to notice:

- `self` is a **recordset** (possibly many records), so methods loop with
  `for equipment in self`.
- `days_on_loan` is a **computed field**: not stored, recalculated when read.
- `UserError` shows a friendly error dialog to the user and cancels the
  whole operation (the database transaction is rolled back).
- `action_lend` / `action_return` will be called by buttons.

**`models/res_partner.py`** - **extending an existing model**. No `_name`,
only `_inherit`: we add a field to the Contacts model defined in `base`.

```python
from odoo import fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    equipment_ids = fields.One2many('office.equipment', 'borrower_id', string="Borrowed Equipment")
```

A `One2many` stores nothing itself: it is the "reverse" of the
`borrower_id` Many2one.

**`security/ir.access.csv`** - who may do what. **Without this, nobody can
see your model** (Odoo denies by default).

```csv
id,name,model_id,group_id/id,operation,domain
access_office_equipment_user,office.equipment.user,office.equipment,base.group_user,crud,
```

This grants internal users (`base.group_user`) **c**reate, **r**ead,
**u**pdate, **d**elete on `office.equipment`.

**`views/office_equipment_views.xml`** - the screens. Each `<record>` creates
a row in the database (an `ir.ui.view` or an action) with a stable XML id.

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="office_equipment_view_list" model="ir.ui.view">
        <field name="name">office.equipment.list</field>
        <field name="model">office.equipment</field>
        <field name="arch" type="xml">
            <list decoration-muted="state == 'available'">
                <field name="name"/>
                <field name="serial_number"/>
                <field name="borrower_id"/>
                <field name="loan_date"/>
                <field name="state"/>
            </list>
        </field>
    </record>

    <record id="office_equipment_view_form" model="ir.ui.view">
        <field name="name">office.equipment.form</field>
        <field name="model">office.equipment</field>
        <field name="arch" type="xml">
            <form>
                <header>
                    <button name="action_lend" string="Lend" type="object" class="btn-primary"
                            invisible="state != 'available'"/>
                    <button name="action_return" string="Return" type="object"
                            invisible="state != 'lent'"/>
                    <field name="state" widget="statusbar"/>
                </header>
                <sheet>
                    <group>
                        <group>
                            <field name="name"/>
                            <field name="serial_number"/>
                            <field name="purchase_price"/>
                        </group>
                        <group>
                            <field name="borrower_id" readonly="state == 'lent'"/>
                            <field name="loan_date" readonly="1"/>
                            <field name="days_on_loan" invisible="state != 'lent'"/>
                        </group>
                    </group>
                </sheet>
            </form>
        </field>
    </record>

    <record id="office_equipment_view_search" model="ir.ui.view">
        <field name="name">office.equipment.search</field>
        <field name="model">office.equipment</field>
        <field name="arch" type="xml">
            <search>
                <field name="name"/>
                <field name="borrower_id"/>
                <filter name="filter_lent" string="Lent" domain="[('state', '=', 'lent')]"/>
                <filter name="filter_available" string="Available" domain="[('state', '=', 'available')]"/>
            </search>
        </field>
    </record>

    <record id="office_equipment_action" model="ir.actions.act_window">
        <field name="name">Equipment</field>
        <field name="res_model">office.equipment</field>
        <field name="view_mode">list,form</field>
    </record>
</odoo>
```

- `type="object"` buttons call the Python method with the same `name`.
- `invisible="..."` / `readonly="..."` are Python-like expressions evaluated
  on the current record.

**`views/res_partner_views.xml`** - **extending an existing view**. We take
the Contact form from `base` and add a tab before the *Notes* tab, finding
it by its `name`.

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="res_partner_view_form_inherit_equipment_loan" model="ir.ui.view">
        <field name="name">res.partner.form.inherit.equipment.loan</field>
        <field name="model">res.partner</field>
        <field name="inherit_id" ref="base.view_partner_form"/>
        <field name="arch" type="xml">
            <page name="internal_notes" position="before">
                <page name="borrowed_equipment" string="Borrowed Equipment">
                    <field name="equipment_ids" readonly="1">
                        <list>
                            <field name="name"/>
                            <field name="serial_number"/>
                            <field name="loan_date"/>
                        </list>
                    </field>
                </page>
            </page>
        </field>
    </record>
</odoo>
```

**`views/equipment_loan_menus.xml`** - menus. The top-level menu becomes a
new app on the home screen. It is loaded **last** because it refers to the
action defined earlier.

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <menuitem id="equipment_loan_menu_root" name="Equipment Loan" sequence="100"/>
    <menuitem id="equipment_loan_menu_equipment" name="Equipment"
              parent="equipment_loan_menu_root" action="office_equipment_action"/>
</odoo>
```

### Install and try it

```sh
cd ~/odoo-dev/odoo
./odoo-bin -d consult --addons-path=odoo/addons,addons,../my-addons -i equipment_loan --dev=all
```

1. Reload the browser: an **Equipment Loan** app appears. Create a laptop.
2. Click **Lend** without a borrower: you get the `UserError` message.
3. Pick a borrower, click **Lend**: the status bar moves to *Lent*.
4. Open that contact in the **Contacts** app: the new **Borrowed
   Equipment** tab lists the laptop.

### Change it: the edit / update loop

Add a field `notes = fields.Text()` to `OfficeEquipment` and show it in the
form view. Then:

| You changed... | What to do |
| --- | --- |
| Python method code only | With `--dev=all` the server restarts by itself. Reload the page. |
| A view (XML) | With `--dev=all`, just reload the page. |
| A **field** (added/removed/renamed), the manifest, security, or data files | **Update the module**: stop the server, run again with `-u equipment_loan` instead of `-i`. |

`-u` (update) is the step beginners forget most. If "nothing happened", update
the module.

### Add a test

Create `equipment_loan/tests/__init__.py` with `from . import test_office_equipment`
and `equipment_loan/tests/test_office_equipment.py`:

```python
from odoo.exceptions import UserError
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestOfficeEquipment(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.borrower = cls.env['res.partner'].create({'name': "Alice"})
        cls.laptop = cls.env['office.equipment'].create({'name': "Laptop 1"})

    def test_lend_requires_borrower(self):
        with self.assertRaises(UserError):
            self.laptop.action_lend()

    def test_lend_and_return(self):
        self.laptop.borrower_id = self.borrower
        self.laptop.action_lend()
        self.assertEqual(self.laptop.state, 'lent')
        self.assertIn(self.laptop, self.borrower.equipment_ids)

        self.laptop.action_return()
        self.assertEqual(self.laptop.state, 'available')
        self.assertFalse(self.laptop.borrower_id)
```

Run it on a separate throwaway database:

```sh
./odoo-bin -d test_equipment --addons-path=odoo/addons,addons,../my-addons \
    -i equipment_loan --test-enable --stop-after-init
```

Look for `0 failed, 0 error(s) of 2 tests` near the end of the log.

## 5. Beginner mistakes (and how to avoid them)

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Forgot to update the module after adding a field | `field "notes" does not exist` / column missing | Restart with `-u your_module`. |
| No access rights for a new model | Menu missing, or "You are not allowed to access..." | Add a row to `security/ir.access.csv` and list the file in the manifest. |
| Module folder not in `--addons-path` | Module not found / not in the Apps list | Add its **parent** folder to `--addons-path`, then Apps -> *Update Apps List*. |
| File not listed in manifest `data` | Your view or menu never appears | Add it to `data`, in the right order. |
| Python file not imported in `__init__.py` | Model does not exist | Import it in `models/__init__.py`. |
| Treating `self` as a single record | `Expected singleton` error | Loop with `for rec in self:` or call `self.ensure_one()`. |
| Editing core files in `addons/` | Changes lost on update, merge conflicts | Extend with `_inherit` in your own module. |
| Calling `env.cr.commit()` in code | Data half-saved on errors, broken tests | Never commit manually; Odoo commits at the end of each request. |
| Writing SQL by hand | Cache shows stale data, security bypassed | Use the ORM (`search`, `create`, `write`). |

## 6. When to customize, and how to specify it

Customization (a custom module) is the **last** option, after standard
features, configuration and no-code automation. It is justified when:

- the requirement is a real business differentiator or a legal obligation, and
- no standard feature, setting, automation rule or process change covers it, and
- the client accepts the cost: development, testing, and maintenance at **every** version upgrade.

A good specification for a developer contains:

| Section | Content | Example (Maple Seating) |
| --- | --- | --- |
| Business need | Who needs what, and why | "Showroom staff must see which chairs are on loan to customers for trials." |
| Current standard behavior | What Odoo does today, which you checked | "No standard notion of a trial loan." |
| Expected behavior | Step by step, from the user's point of view | "Button *Lend* on a chair; requires a borrower; sets status *Lent*..." |
| Data | New fields, their type, mandatory or not, who can edit | "Borrower (contact, mandatory to lend), Loan date (date, read-only)." |
| Access | Which user groups can read / edit | "All internal users can read and edit." |
| Screens | Which views change; sketch or screenshot | "New app menu; new tab on the contact form." |
| Acceptance tests | Concrete scenarios with expected results | "Lend without borrower -> error message." |
| Out of scope | What is explicitly not included | "No email reminders in this phase." |

The Equipment Loan module in section 4 is exactly the implementation of the
example column above. Compare them: a precise specification maps almost line
by line to code.

## 7. Going deeper (optional)

If you want to go further on the technical side, read in this order:

1. [Architecture Overview](reference/ARCHITECTURE.md) - how the server, ORM, modules and web client fit together.
2. [Developer Guidelines](reference/DEVELOPER_GUIDELINES.md) - coding rules, tests, git workflow.
3. [Run and Deploy Guide](reference/DEPLOYMENT.md) - local setup, production deployment, backups, deploying only some apps.
4. Official tutorial "Server framework 101": <https://www.odoo.com/documentation/master/developer/tutorials/server_framework_101.html>

## 8. Self-check

1. What is the difference between <code>_name</code> and <code>_inherit</code> in a model class?
   <details><summary>Answer</summary><code>_name</code> defines a new model (a new table). <code>_inherit</code> alone extends an existing model defined by another module, adding fields or changing behavior.</details>
2. A developer added a field but users don't see it after a restart. What is the most likely missing step?
   <details><summary>Answer</summary>Updating the module (<code>-u module_name</code>), and adding the field to a view.</details>
3. Why does a new model need a row in <code>security/ir.access.csv</code>?
   <details><summary>Answer</summary>Odoo denies access by default. Without a permission row nobody (except the superuser) can read or edit the model.</details>
4. Which three questions should be answered before accepting a customization?
   <details><summary>Answer</summary>Is it a real business need or legal obligation? Can no standard feature, configuration, automation or process change cover it? Does the client accept the development and upgrade cost?</details>
5. Name four sections of a good specification.
   <details><summary>Answer</summary>Any four of: business need, current standard behavior, expected behavior, data, access, screens, acceptance tests, out of scope.</details>
