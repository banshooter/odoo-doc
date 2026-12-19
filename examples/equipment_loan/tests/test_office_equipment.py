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
