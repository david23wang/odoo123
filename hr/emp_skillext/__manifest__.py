# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': 'Hr Training  Extended',
    'category': 'Human Resources/Employees',
    'sequence': 95,
    'summary': 'employee Training and Examination Module',
    'depends': [
                'hr_skills','emp_ext'
    ],
    'data': [
        'data/data.xml',
        'views/hr_views.xml',

        'security/ir.access.csv',

    ],
    'application': True,
    'demo': [
        
    ],

 
}
