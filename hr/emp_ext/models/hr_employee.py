from random import randint


from odoo import api, fields, models, _
from odoo.fields import Domain

class HrEmployeePublic(models.Model):
    _inherit = 'hr.employee.public'
    


    udf_lineids = fields.One2many('hr.udfcateform', 'employee_id', string="明细")


class HrEmployee(models.Model):
    _inherit = 'hr.employee'
    _order = 'int_display_postion, name, id'
    udf_lineids = fields.One2many('hr.udfcateform', 'employee_id', string="明细")

    int_display_postion = fields.Integer(string='显示位置', default=100)


class HrUdfcateform(models.Model):
    _name = 'hr.udfcateform'


    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)


    cate_id = fields.Many2one(
        comodel_name='hr.udfcategory', 
        required=True,
        index=True,
        ondelete="cascade",
        domain="[('tp', '=', '职工类')]",
        string="类型名",
        default=lambda self: self.env['hr.udfcategory'].search(
        [('tp', '=', '职工类'),('defaultflag','=', True)],
        limit=1,
        ),
        )
    employee_id = fields.Many2one('hr.employee', string="姓名", required=True, ondelete='cascade', index=True)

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



class HrUdfcategory(models.Model):
    _name = 'hr.udfcategory'


    def _get_default_color(self):
        return randint(1, 11)

    name = fields.Char(string="名称", index='trigram', required=True, translate=True)
    company_id = fields.Many2one(comodel_name='res.company', tracking=True)

    color = fields.Integer(string='标签色', default=_get_default_color)

    sequence = fields.Integer(default=10)

    
    tp = fields.Selection([
        ('职工类', '职工类'),
     ], string="类型",default='职工类')

    code = fields.Char(string="编码", default='0001')

    alertflag = fields.Boolean("警示项",default=False)
    defaultflag = fields.Boolean("默认项",default=False)
    
    # _name_uniq = models.Constraint(
    #     'unique (code)',
    #     '同分类下，code不能重复!',
    # )

    _tp_code_uniq = models.Constraint(
            'unique (tp, code)',
            '同一类型下编码已存在！',
        )