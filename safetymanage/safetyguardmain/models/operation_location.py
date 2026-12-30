import json


from odoo import api, fields, models

class SafetyguardmainOperationlocation(models.Model):
    _name = 'safetyguardmain.operationlocation'
    _description = '作业地点'

    name = fields.Char("作业地点", required=True, translate=True)

    # city_id = fields.Many2one(comodel_name='res.city', string='县区', required=True, index=True)
    
    # country_id = fields.Many2one(related='city_id.country_id', string='Country', store=True)
    # country_code = fields.Char(related='city_id.country_code', store=True)
    # zipcode = fields.Char(related="city_id.zipcode", store=True)
    company_id = fields.Many2one('res.company', required=True,  default=lambda self: self.env.company)

    city_ids = fields.Many2many(
    comodel_name='res.city',
    relation='operationlocation_res_city_rel',   # 中间表名，按你的模型名改
    column1='operationloc_id',               # 本模型在中间表的列名
    column2='res_city_id',                 # res.city 在中间表的列名
    string='县区',
    required=True,                         # Many2many 上 required 约束较弱，见下方说明
    index=True,                            # Many2many 本身不建单列索引，见下方说明
    )


    zipcodejson = fields.Text(string='县区邮编JSON', compute='_compute_zipcodejson', store=True, readonly=True)

    @api.depends('city_ids')
    def _compute_zipcodejson(self):
        for rec in self:
            data = [
                {'city_id': c.id, 'city_name': c.name, 'zipcode': c.zipcode or ''}
                for c in rec.city_ids
            ]
            rec.zipcodejson = json.dumps(data, ensure_ascii=False, indent=2)