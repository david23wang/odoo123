# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': 'Kfdata',
    'category': 'Human Resources/Employees',
    'summary': '处理所有加载数据（员工、供应商、客户、设备）',
    'images': [
        # 'static/src/img/default_image.png',
    ],
    'depends': ['base','l10n_cn','hr','contacts','emp_ext','contact_ext','maintenance_ext','maintenance','safetyguardmain'

    ],
    'data': [
            # 基本信息，包括公司，项目
            'data/basic.xml',
            # 下面是员工数据========================

            'data/emp.xml',
            # ===========================================
            # =====================下面是劳务供应商＝＝＝＝＝＝＝＝
            'data/provider.xml',            
            
           
            # 下面是公司采购商(上家)测试数据========================
            'data/upstreampartner.xml',
            # ===========================================设备
            'data/equipment.xml',
            # =======================================施工地点====================================
             'data/loc.xml',
             # ==================================通道门===========
             'data/accessdoor.xml',
              # ==================================线路===========
             'data/railline.xml',
            # ==================================产品===========
             'data/product.xml',
             # ========================施工计划====================================================
            'data/plan.xml',

    ],
    'demo': [
        
    ],
    'other_files': [
        
    ],
    'application': True,
    'assets': {
        
    },

}
