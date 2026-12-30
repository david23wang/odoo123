# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': 'HR  Extended',
    'category': 'Human Resources/Employees',
    'sequence': 95,
    'summary': 'extend employee information',
    'depends': [
        'hr',
        'base_address_extended'
    ],
    'data': [
        'data/data.xml',
        'views/hr_category_views.xml',
        'views/hr_views.xml',

        'security/ir.access.csv',

    ],
    'application': True,
    'demo': [
        
    ],

 
}
