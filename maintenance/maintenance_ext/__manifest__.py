# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': 'Maintenance  Extended',
    'category': 'Supply Chain/Maintenances',
    'sequence': 95,
    'summary': 'extend equipment information',
    'depends': [
        'emp_ext','maintenance'    ],
    'data': [
        'data/data.xml',
        'views/maintenance_views.xml',
        'views/maintenanceudf_views.xml',

        'security/ir.access.csv',

    ],
    'application': True,
    'demo': [
        
    ],

 
}
