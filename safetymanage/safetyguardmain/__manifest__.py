# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': 'Safetyguardmain',
    'category': 'Human Resources/Employees',
    'summary': 'Centralize Safety Management information',
    'images': [
        # 'static/src/img/default_image.png',
    ],
    'depends': ['base','hr','contacts','emp_ext','contact_ext','maintenance_ext', 'emp_skillext'

    ],
        'post_init_hook': 'safetyguard_post_init',

    'data': [
        'security/security.xml',
        'data/safetyguardmain_data.xml',
        'data/data.xml',

        'views/model_views.xml',
        'views/actiontask_views.xml',
        'views/operationloc.xml',
        'views/res_config_settings_views.xml',
        'views/constructionplan.xml',
        'views/res_partner_views.xml',       
        'views/accessdoor.xml',
        'views/railline.xml',
        'views/audit.xml',

        "wizard/batch.xml",

        'views/plantp.xml',


        'views/menu_views.xml',
        'report/report_templates.xml',
        'report/report_plan.xml',       
        'report/report_plan_tp.xml',

        'report/menu_reports.xml',


        'security/ir.access.csv',
    ],


    'demo': [
        
    ],
    'other_files': [
        
    ],
    'application': True,
    'assets': {
        
    },

}
