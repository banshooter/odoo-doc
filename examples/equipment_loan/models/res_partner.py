from odoo import fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    equipment_ids = fields.One2many('office.equipment', 'borrower_id', string="Borrowed Equipment")
