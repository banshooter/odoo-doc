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
