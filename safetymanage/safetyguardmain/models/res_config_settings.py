
from odoo import api, fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'



    pay_invoices_online1 = fields.Boolean(config_parameter='safetyguardmain.enable_portal_payment')

    safety_api_url = fields.Char(
        string='API URL', config_parameter='safetyguardmain.api_url')
    # 安全施工计划 equipement-categories
    equipment_category_id = fields.Many2one(
        'maintenance.equipment.category',
        string='巡检仪默认设备类别',
        config_parameter='safetyguardmain.default_equipment_category_id',
    )
    
    # @api.model
    # def get_values(self):
    #     res = super().get_values()
        
    #     param = self.env['ir.config_parameter'].sudo().get_param(
    #         'safetyguardmain.bl_safety_par1')

    #     res.update(bl_safety_par1=(param == 'True'))
    #     return res

    # def set_values(self):
    #     super().set_values()
    #     self.env['ir.config_parameter'].sudo().set_param(
    #         'safetyguardmain.bl_safety_par1', self.bl_safety_par1)