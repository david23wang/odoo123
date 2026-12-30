# Part of Odoo. See LICENSE file for full copyright and licensing details.


from odoo import api, fields, models, _
from odoo.fields import Domain


class ResPartner(models.Model):
    _inherit = "res.partner"


    udf_lineids = fields.One2many('contact.udfcateform', 'partner_id', string="明细")


class HrUdfcategory(models.Model):
    _inherit = 'hr.udfcategory'

    tp = fields.Selection(
        selection_add=[
            ('劳务外协类', '劳务外协类'),      # 新增选项
            
        ],
        ondelete={'劳务外协类': 'set default'},
    )


class ContactUdfcateform(models.Model):
    _name = 'contact.udfcateform'

    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)


    cate_id = fields.Many2one(
        comodel_name='hr.udfcategory',
        required=True,
        index=True,
        ondelete="cascade",
        domain="[('tp', '=', '劳务外协类')]",
        string="类型名",
        default=lambda self: self.env['hr.udfcategory'].search(
        [('tp', '=', '劳务外协类'),('defaultflag','=', True)],
        limit=1,
        ),
        )
    partner_id = fields.Many2one('res.partner', string="姓名", required=True, ondelete='cascade', index=True)

    name = fields.Char(related="cate_id.name",store=True)
    tp = fields.Selection(related="cate_id.tp",store=True)
    udfval = fields.Char(string="标签值")

    date_start = fields.Date(string="开始时间", required=True, default=fields.Date.context_today)
    date_end = fields.Date(string="结束时间")
    date_warnflag= fields.Boolean("提醒标志")
    att_file = fields.Binary(string="附件")

    _date_check = models.Constraint(
        'CHECK ((date_start <= date_end OR date_end IS NULL))',
        '结束时间必须大于开始时间',
    )


