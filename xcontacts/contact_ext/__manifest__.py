# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
   
    'name': 'Contacts Extended',
    'category': 'Sales/CRM',

    'sequence': 95,
    'summary': 'extend contacts information',
    'depends': [
        'emp_ext' ,'base' ],
    'data': [
        'data/data.xml',
        'views/contact_views.xml',
        'views/contactudf_views.xml',

        'security/ir.access.csv',

    ],
    'application': True,
    'demo': [
        
    ],

 
}
