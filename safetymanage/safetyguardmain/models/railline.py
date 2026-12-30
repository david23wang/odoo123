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



class SafetyguardmainRailline(models.Model):
	_name = 'safetyguardmain.railline'
	_description = '线路'
	_explanation = "铁路线路信息."


	name = fields.Char('名称')
	start_chainage=fields.Char(string='起点里程')
	end_chainage=fields.Char(string='终点里程')

	color = fields.Integer(string='Color Index', export_string_translation=False)
	company_id = fields.Many2one('res.company', required=True,  default=lambda self: self.env.company)
	active = fields.Boolean('Active',  default=True, store=True, readonly=False)

	#======================================================================== 
	


	_name_uniq = models.Constraint(
	    'unique (name)',
	    '名称不能重复',
	)
