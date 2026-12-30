# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': 'install JG addons',
    'category': 'Human Resources/Employees',
    'summary': 'Install 前置组件',
    'images': [
        # 'static/src/img/default_image.png',
    ],
    'depends': ['web','stock','contacts','hr','maintenance'

    ],
    'data': [
    'views/demo.xml',


        'views/menu_views.xml',
        

        'security/ir.access.csv',
    ],
    'assets': {
        'web.assets_backend': [
            'kfaddon/static/src/js/custom_signature.xml',
            'kfaddon/static/src/js/custom_signature.js',
                       'kfaddon/static/src/js/1.js',

        ],
    },
    'demo': [
        
    ],
    'other_files': [
        
    ],
    'application': True,
  
}
