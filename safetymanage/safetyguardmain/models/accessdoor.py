import datetime
import logging
import random

import ast


from ast import literal_eval
from collections import defaultdict
from dateutil.relativedelta import relativedelta
from markupsafe import Markup


from odoo import api, exceptions, fields, models, modules, _

from odoo.fields import Domain
from odoo.tools import float_compare, float_round

_logger = logging.getLogger(__name__)



class SafetyguardmainAccessdoor(models.Model):
	_name = 'safetyguardmain.accessdoor'
	_description = '进出通道门'
	_explanation = "通道门相关信息."


	name = fields.Char('名称')
	simplename = fields.Char('简码')

	accessdoorno = fields.Char(string='通道门编码',readonly=True)
	color = fields.Integer(string='Color Index', export_string_translation=False)
	company_id = fields.Many2one('res.company', required=True,  default=lambda self: self.env.company)
	active = fields.Boolean('Active',  default=True, store=True, readonly=False)

	#======================================================================== 
	geo_latitude = fields.Float(string='纬度', digits=(10, 7))
	geo_longitude = fields.Float(string='经度', digits=(10, 7))
	barcode = fields.Char(help="Use a barcode to identify this contact.", copy=False, company_dependent=True)
	geofence = fields.Char("电子栅栏")
	responsible_id = fields.Many2one(
        comodel_name='res.partner',
        string="设备单位",
        ondelete='cascade',
        index=True,
        domain = [                
                ('private_partner_type_2', '=', True),
                ('is_company', '=', True),

            ],
    	)
	contact_id = fields.Many2one(
        comodel_name='res.partner',
        string="联系人",
        ondelete='cascade',
        index=True, 
        context={'default_order': 'private_partner_first_contact desc'},
        domain="[('parent_id', '=', responsible_id)]",

        store=True,
    	)

	phone = fields.Char(related="contact_id.phone",store=True,string="电话")


	_name_uniq = models.Constraint(
	    'unique (name)',
	    '名称不能重复',
	)
	_name1_uniq = models.Constraint(
	    'unique (simplename)',
	    '简码不能重复',
	)



	# ---------- 编码自动生成 ----------
	@api.model_create_multi
	def create(self, vals_list):
	    for vals in vals_list:
	        # if not vals.get('code'):
	        vals['accessdoorno'] = self.env['ir.sequence'].next_by_code('safetymanage.accessdoorno')
	    return super().create(vals_list)
