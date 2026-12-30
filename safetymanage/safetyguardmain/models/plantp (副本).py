import datetime
import logging
import random

import ast


from ast import literal_eval
from collections import defaultdict
from dateutil.relativedelta import relativedelta
from markupsafe import Markup

from datetime import date

from odoo import api, exceptions, fields, models, modules, _

from odoo.fields import Domain
from odoo.tools import float_compare, float_round





_logger = logging.getLogger(__name__)



class SafetyguardmainAuditmixin(models.AbstractModel):
    _name = 'safetyguardmain.auditmixin'
    _description = '仅草稿状态可修改/删除 Mixin'


    # 默认状态字段名，子类可覆盖
    _state_field = 'state'
    # 默认草稿值
    _draft_state = 'draft'

    def _check_draft_state(self, action='修改'):
        """校验记录是否全部处于草稿状态，否则抛错"""
        field = self._state_field
        draft = self._draft_state
        for rec in self:
            state = rec[field]
            if state and state != draft:
                raise UserError(
                    '只有草稿状态才能%s，当前状态：%s' % (action, dict(rec._fields[field].selection).get(state, state))
                )

    def write(self, vals):
        # 如果只是改状态字段本身，允许（状态流转需要）
        field = self._state_field
        if field not in vals:
            self._check_draft_state('修改')
        else:
            # 改状态时，只允许从 draft 流转出去，或本身就是 draft
            # 这里按你的业务调整：通常状态流转由专门方法控制，write 改状态也放行
            pass
        return super().write(vals)

    def unlink(self):
        self._check_draft_state('删除')
        return super().unlink()



class SafetyguardmainPlantp(models.Model):
    _name = 'safetyguardmain.plantp'
    _description = '计划分类'


    name = fields.Char('标题')
    planno = fields.Char(string='计划编码',readonly=True)

    color = fields.Integer(string='Color Index', export_string_translation=False)
    company_id = fields.Many2one('res.company', required=True,  default=lambda self: self.env.company)
    active = fields.Boolean('Active',  default=True, store=True, readonly=False)
    cate_id = fields.Many2one(
        comodel_name='hr.udfcategory', 
        required=True,
        index=True,
        ondelete="cascade",
        domain="[('tp', '=', '计划类')]",
        string="类型名",
        default=lambda self: self.env['hr.udfcategory'].search(
        [('tp', '=', '计划类'),('defaultflag','=', True)],
        limit=1,
        ),
        )
    date_start = fields.Date(string='开始时间', copy=False)
    date = fields.Date(string='结束时间', copy=False, index=True, tracking=True)
    # ==========================计划审批信息=========================================
    state = fields.Selection([
        ('draft', '草稿'),
        ('sent', '发送'),
        ('approved', '签发'),

        ('cancel', '取消')
    ], string='状态', readonly=True, index=True, copy=False, default='draft', tracking=True)
    signature = fields.Binary(string='签名',copy=False, attachment=True)
    # ------------------------------------------------------------
    # ACTIONS
    # ------------------------------------------------------------
    def action_send_audit(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("safetyguardmain.action_send_auditwin")
        action['context'] = {
        'default_plantp_id': self.id,
        # 其他需要的默认值或过滤条件
        }
        return action

    def button_submit(self):
        self.write({'state': 'sent'})
        return {}
    def button_reset(self):
        self.write({'state': 'draft'})
        return {}
    # =====================================================
    plantpline_ids = fields.One2many('safetyguardmain.plantpline', 'plantp_id', string="计划明细")
    
    plantpauditline_ids = fields.One2many('safetyguardmain.plantpauditline', 'plantp_id', string="计划明细")


    @api.depends('plantpline_ids')
    def _compute_int_plancount(self):
        for rec in self:
            rec.int_plancount = len(rec.plantpline_ids)


    int_plancount = fields.Integer(string='计划数量', compute='_compute_int_plancount', store=True)


    # =================================
    @api.model
    def _default_plantp_id(self):
        return self.env['safetyguardmain.plantp'].search(
            [], order='create_date desc, id desc', limit=1
        )

    pre_plantp_id =fields.Many2one('safetyguardmain.plantp',string="上一个计划", default=lambda self: self._default_plantp_id())


    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('planno'):
                year, week, _ = date.today().isocalendar()
                seq_num = self.env['ir.sequence'].next_by_code('safetymanage.plantp')
                vals['planno'] = f"{year}{week:02d}-{seq_num}"
                vals['name'] = vals['planno']
        return super().create(vals_list)



class SafetyguardmainPlantpline(models.Model):
    _name = 'safetyguardmain.plantpline'
    _description = '计划分类明细'


    plantp_id = fields.Many2one('safetyguardmain.plantp', string='计划分类', )
    plan_id = fields.Many2one('safetyguardmain.constructionplan', string='施工计划',  
        domain=[('state','=','sent')]

        )

    signature = fields.Binary(string='签名',related="plantp_id.signature", store=True, attachment=True)



class SafetyguardmainPlantpauitline(models.Model):
    _name = 'safetyguardmain.plantpauditline'
    _inherit = ['safetyguardmain.auditmixin']  # 继承 Mixin
    _description = '计划分类审批明细'
    _order = " id desc"



    company_id = fields.Many2one('res.company', 'Company', required=True, index=True, default=lambda self: self.env.company.id)

    plantp_id = fields.Many2one('safetyguardmain.plantp', string='计划分类', )
    state = fields.Selection([
            ('draft', '待办'),

            ('toaudit', '审批'),
            ('finish', '完成'),

            ('cancel', '取消')
        ], string='状态', readonly=False, index=True, copy=False, default='draft', tracking=True)
    auitstate = fields.Selection([
        ('todo', 'todo'),
            ('disagee', '不同意'),
            ('keep', '保留'),
            ('agree', '同意')
        ], string='节点意见', default='todo')
    auittxt = fields.Html(string="内容", default="同意")
    signature = fields.Binary(string='签名',copy=False, attachment=True)
