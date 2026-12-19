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
