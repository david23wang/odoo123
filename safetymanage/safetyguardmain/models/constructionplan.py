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
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


WEEKDAY_CN = {
    0: '星期一',
    1: '星期二',
    2: '星期三',
    3: '星期四',
    4: '星期五',
    5: '星期六',
    6: '星期日',
}
class SafetyguardmainConstructionplan(models.Model):
    _name = 'safetyguardmain.constructionplan'
    _description = '施工计划'
    _explanation = "施工计划相关人机料管理，风险信息."
    _order = "construction_date_week,construction_date,id desc"

    name = fields.Char('标题',related='constructionplanno', store=True)
    constructionplanno = fields.Char(string='施工计划编码',default="末编码", readonly=True)
    color = fields.Integer(string='Color Index', export_string_translation=False)
    company_id = fields.Many2one('res.company', required=True,  default=lambda self: self.env.company)
    active = fields.Boolean('Active',  default=True, store=True, readonly=False)
    # ==========================作业计划审批信息=========================================
    state = fields.Selection([
        ('draft', '草稿'),
        ('sent', '发送'),
        ('linked', '汇集'),
        ('approved', '签发'),

        ('cancel', '取消')
    ], string='状态', readonly=True, index=True, copy=False, default='draft', tracking=True)

    plantp_id = fields.Many2one('safetyguardmain.plantp', string='计划分类',  ondelete='set null')

    pstate = fields.Selection(related="plantp_id.state", string='状态', readonly=True, store=True, copy=False,  tracking=True)
    signature = fields.Binary(string='签名',related="plantp_id.signature", store=True, attachment=True)
    plantpno = fields.Char(related="plantp_id.planno", string='计划集编码',  store=True)
    signdatetime = fields.Datetime(string='签发时间',related="plantp_id.signdatetime",  store=True)


    # ------------------------------------------------------------------------------------------------------------------------------
    # ACTIONS
    # ---------------------------------------------------------------------------------------------
    def action_link_mainplan(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("purchase.action_purchase_history")
        action['domain'] = [('product_id', 'in', self.order_line.product_id.ids)]
        action['display_name'] = _("Purchase Comparison for %s", self.display_name)
        return action
    def button_submit(self):
        self.write({'state': 'sent'})
        return {}
    def button_draft(self):
        self.write({'state': 'draft'})
        return {}
    # =========================作业基本信息============================================
    cate_id = fields.Many2one(
        comodel_name='hr.udfcategory', 
        required=True,
        index=True,
        ondelete="cascade",
        domain="[('tp', '=', '施工计划类')]",
        string="计划类型",
        default=lambda self: self.env['hr.udfcategory'].search(
        [('tp', '=', '施工计划类'),('defaultflag','=', True)],
        limit=1,
        ),
        )
    location_ids = fields.Many2many('safetyguardmain.operationlocation', 'constructionplan_rel', 'plan_id', 'loc_id', string='作业地点', check_company=True)
    regional_project_office_id = fields.Many2one(
        comodel_name='res.partner',
        string="区域项目部",
        ondelete='cascade',
        index=True,
        domain = [                
                ('private_partner_type_1', '=', True),
            ],
        required=True,
        help="区域项目部",
    )

    project_shift_leader_ids = fields.Many2many('hr.employee', 'shiftleader_rel', 'plan_id', 'emp_id', string='带班人')
    project_gatekeeping_ids = fields.Many2many('hr.employee', 'gatekeepingleader_rel', 'plan_id', 'emp_id', string='包保（把关）人员')



    # start_location_id = fields.Many2one('safetyguardmain.operationlocation',  string="作业地点(起始)"   )
    # stop_location_id = fields.Many2one('safetyguardmain.operationlocation',  string="作业地点(终点)"   )
    # <field name="start_location_id" />-<field name="stop_location_id" />

    construction_location_type = fields.Selection([("1", "普通工点"),
     ("2", "站场咽喉区"),
     ("3", "多线并行"),
     ("4", "区间正线"),
     ("5", "站内股道区"),
     ("6", "桥隧地段"),
     ("7", "道口/平过道区"),
     ("8", "邻近营业线"),
     ("9", "交叉/并行区")], string="工点情况", tracking=True)
    construction_basic_type = fields.Selection(
        [("1", "路基"),
         ("2", "桥梁"),
         ("3", "路桥"),
         ("4", "路隧"),
         ("5", "桥隧"),
         ("6", "隧道")]
     , string="基础类型", default="1", tracking=True)

    constructionplan_note = fields.Text(string='作业内容' )
 

    construction_mileage= fields.Char(string='作业里程')

    # =========================作业里程============================================
    line_type = fields.Selection(
        selection=[
            ("1", "正线"),
            ("2", "下行"),
            ("3", "上行"),
            ("4", "上下行"),
            ("5", "站内"),
            ("6", "联络线"),
        ],
        string="线路类型",
        index=True,
    )
    # line_name=fields.Char(string='线路名')
    
    line_name = fields.Many2one('safetyguardmain.railline', string='线路名')

    start_chainage=fields.Char(string='起点里程')
    end_chainage=fields.Char(string='终点里程')



    Responsible_id = fields.Many2one(
        comodel_name='res.partner',
        string="主体单位",
        ondelete='cascade',
        index=True,
        domain = [                
                ('private_partner_type_2', '=', True),
                ('is_company', '=', True),

            ],
        required=True,
        help="主体单位主要是公司业务的来源",
    )

    accessdoor_in_id = fields.Many2one('safetyguardmain.accessdoor', string='进通道门')
    accessdoor_out_id = fields.Many2one('safetyguardmain.accessdoor',     string='出通道门')

    accessdoor_same_flag=fields.Boolean(string='通道门同样', default=True)

    @api.onchange('accessdoor_same_flag', 'accessdoor_in_id')
    def _onchange_accessdoor_same(self):
        if self.accessdoor_same_flag:
            self.accessdoor_out_id = self.accessdoor_in_id
        else:
            self.accessdoor_out_id = False


    construction_date = fields.Datetime(string="作业时间", default=fields.Date.context_today)
    construction_date_week = fields.Char(string="星期",store=True, readonly=True,compute='_compute_construction_date_week',)


    regional_project_office_id = fields.Many2one(
        comodel_name='res.partner',
        string="区域项目部",
        ondelete='cascade',
        index=True,
        domain = [                
                ('private_partner_type_1', '=', True),
            ],
        required=True,
        help="区域项目部",
    )


    @api.depends('construction_date')
    def _compute_construction_date_week(self):
        for rec in self:
            if rec.construction_date:
                # weekday(): 周一=0, 周日=6
                rec.construction_date_week = WEEKDAY_CN[rec.construction_date.weekday()]
            else:
                rec.construction_date_week = ''



    # project_shift_leader_id = fields.Many2one(comodel_name='hr.employee', string="带班人")
    
    # project_gatekeeping_id = fields.Many2one(comodel_name='hr.employee', string="包保（把关）人员")

    # =========================人、机、料============================================
    proline_ids = fields.One2many('safetyguardmain.constructionplan.proline', 'plan_id', string="作业料明细")
    equipmentline_ids = fields.One2many('safetyguardmain.constructionplan.equipmentline', 'plan_id', string="作业设备明细")
    hrline_ids = fields.One2many('safetyguardmain.constructionplan.hrline', 'plan_id', string="作业人员明细")
    # equipment_ids = fields.Many2one('maintenance.equipment', string='巡检仪编号')
    # @api.model
    # def _default_equipment_ids(self):
     

    #     param = self.env['ir.config_parameter'].sudo().get_int(
    #         'safetyguardmain.default_equipment_id'
    #     )

    #     if not param:
    #         return []
    #     category_id = int(param)
    #     equipment_ids = self.env['maintenance.equipment'].search([
    #         ('category_id', '=', category_id)
    #     ])
    #     return [(6, 0, equipment_ids.ids)]
  

    @api.depends('equipmentline_ids.equipment_id', 'equipmentline_ids.category_id')
    def _compute_equipment_ids(self):
        config_category_id = self.env['ir.config_parameter'].sudo().get_int(
            'safetyguardmain.default_equipment_category_id'
        )
        for rec in self:
            if not config_category_id:
                rec.equipment_ids = self.env['maintenance.equipment']
                continue
            matched = rec.equipmentline_ids.filtered(
                lambda l: l.category_id.id == config_category_id and l.equipment_id
            )
            # 无论 matched 是否为空，都赋值
            rec.equipment_ids = matched.mapped('equipment_id')



    equipment_ids = fields.Many2many('maintenance.equipment',compute='_compute_equipment_ids',   string='巡检仪编号')


    @api.depends('hrline_ids.contact_id')
    def _compute_workteamleader_ids(self):
        for rec in self:
            rec.workteamleader_ids = rec.hrline_ids.mapped('contact_id')

    workteamleader_ids = fields.Many2many(
            'res.partner',
            'constructionplan_teamleader_rel'
            'plan_id',
            'contact_id',
            compute='_compute_workteamleader_ids',

            string="作业队班组长",
            readonly=True,
        )

    # =======================================================下面相关动作===========================
    def action_manual_save(self):
        pass
    def action_view_tasks(self):
        action = self.env['ir.actions.act_window'].with_context(active_id=self.id)._for_xml_id('safetyguardmain.action_safetyguardmain_plan')
        action['display_name'] = self.name
        context = action['context'].replace('active_id', str(self.id))
        context = ast.literal_eval(context)
        context.update({
            'create': self.active,
            'active_test': self.active,
            'active_id': self.id,

            })
        action['context'] = context
       
        return action

    # ---------- 编码自动生成 ----------
    @api.model_create_multi
    def create(self, vals_list):
        # for vals in vals_list:
        #     # if not vals.get('code'):
        #     vals['constructionplanno'] = self.env['ir.sequence'].next_by_code('safetymanage.constructionplan')
        #     vals['name'] =    vals['constructionplanno']
        # 编码会在签发后生成
        records = super().create(vals_list)

        # # 读取配置项里的设备分类 id
        # config_category_id = self.env['ir.config_parameter'].sudo().get_int(
        #     'safetyguardmain.default_equipment_category_id'
        # )
        # if config_category_id:
        #     for plan in records:
        #         # 过滤明细中 category_id 等于配置分类的设备
        #         matched = plan.equipmentline_ids.filtered(
        #             lambda l: l.category_id.id == config_category_id and l.equipment_id
        #         )
        #         if matched:
        #             plan.equipment_ids = [(6, 0, matched.mapped('equipment_id').ids)]
        return records


    def write(self, vals):
        admin_flag = self.env.context.get('default_admin_flag')
        if not admin_flag:
            for rec in self:
                if rec.state !='draft':
                   raise UserError('只有草稿状态才能删除')
        return super().write(vals)

    def unlink(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError('只有草稿状态才能删除')
        return super().unlink()



    # ==========================================================print info related=====
    pdf_parameter = fields.Integer(
        string='行数',
        compute='_compute_constructionplan_note_lines',
        store=True,
    )
    int_print_first_page = fields.Integer(default=5)
    int_print_page_count = fields.Integer(default=15)

    @api.depends('constructionplan_note', 'proline_ids', 'equipmentline_ids', 'hrline_ids')
    def _compute_constructionplan_note_lines(self):
        for rec in self:
            note_lines = rec.constructionplan_note.count('\n') + 1 if rec.constructionplan_note else 0
            rec.pdf_parameter = (
                note_lines
                + len(rec.proline_ids)
                + len(rec.equipmentline_ids)
                + len(rec.hrline_ids)
            )

    def get_first_pages(self):
        """把作业内容按每页 lines_per_page 行切分"""
        self.ensure_one()
        text = self.constructionplan_note or ''
        lines = text.splitlines()
        pages = []
        i=0
        for line in lines:
            pages.append(line)
            if i>6:
                break
            i = i +1

        return pages

    def get_print_pdf_options(self,op=1):
        self.ensure_one()
        text = self.constructionplan_note or ''
        lines = text.splitlines()
        return {
            # 'first_page':8,
            # 'lines_per_page': 30,
            # 'total_lines': len(lines),
            'textdata': lines,
            # ''
            # 'section1_firstpage':1,
            # 'section1_firstpage_data':lines,
            

            # 'section2_contentpage':1,

            # 'section2_contentpage_data':lines,

            }




class SafetyguardmainConstructionplanEquipmentline(models.Model):
    _name = 'safetyguardmain.constructionplan.equipmentline'
    _description = '施工计划－设备列表'
    _explanation = "施工计划设备信息."

    plan_id = fields.Many2one('safetyguardmain.constructionplan', string='施工计划',  ondelete='restrict', index=True, check_company=True )

    equipment_id = fields.Many2one('maintenance.equipment', string='设备名',  ondelete='restrict', index=True, check_company=True )
    category_id = fields.Many2one(related="equipment_id.category_id",store=True, string='设备分类')
    model = fields.Char(related="equipment_id.model",store=True, string='型号')
    serial_no = fields.Char(related="equipment_id.serial_no",store=True, string='编码')
    equipment_qty = fields.Float(string='数量', default=1, digits='数量', required=True)

    company_id = fields.Many2one(related="plan_id.company_id", store=True)

class SafetyguardmainConstructionplanHrline(models.Model):
    _name = 'safetyguardmain.constructionplan.hrline'
    _description = '施工计划－劳务列表'
    _explanation = "施工计划劳务信息."

    plan_id = fields.Many2one('safetyguardmain.constructionplan', string='施工计划',  ondelete='restrict', index=True, check_company=True )


    partner_id = fields.Many2one(
        comodel_name='res.partner',
        string="劳务公司",
        ondelete='cascade',
        index=True,
        domain=['&',('private_partner_type_0', '=', True),'|', ('is_company', '=', True), ('parent_id', '=', False)],

        required=True,
    )
    contact_id = fields.Many2one(
        comodel_name='res.partner',
        string="作业队班组长",
        ondelete='cascade',
        index=True,
        domain=[ ('is_company', '=', False)],
       
    )
    company_id = fields.Many2one(related="plan_id.company_id", store=True)

    product_id = fields.Many2one(
        comodel_name="product.product",
        string="服务类型",
        change_default=True,
        ondelete="restrict",
        index="btree_not_null",
        domain = [('type', '=', 'service')],
        required=True,
        check_company=True,
    )
    product_qty = fields.Float(string='数量', default=1, digits='数量', required=True)
    uom_id = fields.Many2one(related="product_id.uom_id", store=True, string='单位',  ondelete='restrict')
