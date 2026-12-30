from random import randint


from odoo import api, fields, models, _
from odoo.fields import Domain

class HrEmployeePublic(models.Model):
    _inherit = 'hr.employee.public'
    train_lineids = fields.One2many('hr.resume.lineext', 'employee_id', string="培训考核明细")


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    train_lineids = fields.One2many('hr.resume.lineext', 'employee_id', string="培训考核明细")



class HrUdfcategory(models.Model):
    _inherit = 'hr.udfcategory'

    tp = fields.Selection(
        selection_add=[
            ('培训考核类', '培训考核类'),      # 新增选项
            
        ],
        ondelete={'培训考核类': 'set default'},
    )

class HrResumeLineext(models.Model):
    _name = "hr.resume.lineext"
    _order = "cate_id,line_type_id, date_end desc, date_start desc"

    cate_id = fields.Many2one(
        comodel_name='hr.udfcategory', 
        ondelete="cascade",
        domain="[('tp', '=', '培训考核类')]",
        string="培训考核科目",
        default=lambda self: self.env['hr.udfcategory'].search(
        [('tp', '=', '培训考核科目'),('defaultflag','=', True)],
        limit=1,
        ),
        )
    name = fields.Char(related="cate_id.name", string="考核培训科目", store=True, require=False)
    score = fields.Float(default=0,string="成绩")
    code = fields.Char(related="cate_id.code", string="考核培训编码", store=True, require=False)


    employee_id = fields.Many2one('hr.employee', string="姓名", required=True, ondelete='cascade', index=True)
    avatar_128 = fields.Image(related='employee_id.avatar_128')
    company_id = fields.Many2one(related='employee_id.company_id')
    department_id = fields.Many2one(related='employee_id.department_id')
    date_start = fields.Date(required=True, string="日期", default=fields.Date.context_today)
    date_end = fields.Date(string="结束日期")
    duration = fields.Integer(string="时长")
    description = fields.Html(string="备注", translate=True)
    active = fields.Boolean('Active', default=True, store=True, readonly=False)
    def _get_type(self):
        rec= self.env['hr.resume.line.type'].search(['|',('name','=','培训'),('name', '=', 'Training')], limit=1)
        return rec.id if rec else False

    line_type_id = fields.Many2one('hr.resume.line.type', string="Type", index=True,default=_get_type)

    is_course = fields.Boolean(related='line_type_id.is_course')
    course_type = fields.Selection(
        string="Course Type",
        selection=[('external', 'External')],
        default='external',
        required=True
    )
    color = fields.Char(compute='_compute_color', default='#000000')
    external_url = fields.Char(string="External URL", compute='_compute_external_url', store=True, readonly=False)
    certificate_file = fields.Binary(string="附件")
    resume_line_properties = fields.Properties(
        'Properties',
        definition='line_type_id.resume_line_type_properties_definition'
    )

    _date_check = models.Constraint(
        'CHECK ((date_start <= date_end OR date_end IS NULL))',
        'The start date must be anterior to the end date.',
    )

    @api.onchange('external_url')
    def _onchange_external_url(self):
        if not self.name and self.external_url:
            website_name_match = re.search(r'((https|http):\/\/)?(www\.)?(.*)\.', self.external_url)
            if website_name_match:
                self.name = website_name_match.group(4).capitalize()

    @api.depends('course_type')
    def _compute_external_url(self):
        for resume_line in self:
            if resume_line.course_type != 'external':
                resume_line.external_url = ''

    @api.depends('course_type')
    def _compute_color(self):
        for resume_line in self:
            if resume_line.course_type == 'external':
                resume_line.color = '#a2a2a2'



