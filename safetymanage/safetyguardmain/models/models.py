# -*- coding: utf-8 -*-

import datetime
import logging
import random

from ast import literal_eval
from collections import defaultdict
from dateutil.relativedelta import relativedelta
from markupsafe import Markup


from odoo import api, exceptions, fields, models, modules, _

from odoo.fields import Domain
from odoo.tools import float_compare, float_round

_logger = logging.getLogger(__name__)


class HrUdfcategory(models.Model):
    _inherit = 'hr.udfcategory'

    tp = fields.Selection(
        selection_add=[
            ('施工计划类', '施工计划类'),      # 新增选项
              ('计划类', '计划类'),      # 新增选项
        ],
       ondelete={'施工计划类': 'set default', '计划类': 'set default'},

    )



class ResPartner(models.Model):
    _inherit = 'res.partner'


    def _default_flag(self):
        if self.employee:
            return True
        else:
            return False

    private_partner_type_0= fields.Boolean(string="供应商标志",default=False)
    private_partner_type_1= fields.Boolean(string="员工标志",default=_default_flag,readonly=True)
    private_partner_type_2= fields.Boolean(string="上游标志",default=False)
    private_partner_first_contact= fields.Boolean(string="第一联络人",default=False)
    private_partner_second_contact= fields.Boolean(string="第二联络人",default=False)


class SafetyguardmainTask(models.Model):
    _name = 'safetyguardmain.task'
    _description = ''
    _explanation = "Represents ."

    name = fields.Char('Leads')




class SafetyguardmainActiontask(models.Model):
    _name = 'safetyguardmain.actiontask'
    _description = 'Safety Management Task'
    _order = 'id desc'

    # ---------- 基本信息 ----------
    name = fields.Char(string='标题', required=True)

    code = fields.Char(string='编码', readonly=True)

    # ---------- 作业时间与备注 ----------
    start_time = fields.Datetime(string='开始时间',default=fields.Datetime.now, readonly=True)
    work_note = fields.Text(string='作业备注', readonly=True)

    # ---------- 关联信息 ----------
    user_id = fields.Many2one(
        'res.users', string='Responsible',
        default=lambda self: self.env.user, index=True)


    # company_id = fields.Many2one('res.company', required=True, tracking=True)


    # ---------- 状态与日期 ----------
    state = fields.Selection(
        selection=[('draft', 'Draft'), ('running', 'Running'),
                   ('done', 'Done'), ('cancelled', 'Cancelled')],
        string='Status', default='draft')

    active = fields.Boolean(string='Active', default=True)
    
    actiontype = fields.Selection(
        selection=[('auto', '自动'), ('manual', '主动')],
        string='检查方式', default='auto')

    # -------------------------------------------------------------------------------------------
    line_ids = fields.One2many('safetyguardmain.actiontaskline', 'task_id', string="明细")
    # ===========================================================================================

    _code_uniq = models.Constraint(
        'unique (code)',
        'The  code must be unique.',
    )

    # ---------- 编码自动生成 ----------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            # if not vals.get('code'):
            vals['code'] = self.env['ir.sequence'].next_by_code('safetymanage.task')

        return super().create(vals_list)



    # =======================================服务器CRON＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
    def process_data(self):
        today = fields.Date.today()

        for task in self:
            work_note = '本次检查发现：'
            # hrudfcatform_id
            domain1 = Domain.AND(
                [
                    Domain("date_warnflag", "=", True),
                    Domain.OR(
                        [
                            Domain("date_end", "!=", False),
                            Domain("date_end", "<", today),
                        ],
                    ),
                ],
            )
            udfrows = self.env["hr.udfcateform"].search(domain1)
            for row in udfrows:
                name = row.name
                udfval = row.udfval
                empnm =  row.employee_id.name
                txt = f"\n检查对象：{empnm}，证书名：{name}，编码：{udfval},风险类型：过期"
                self.env['safetyguardmain.actiontaskline'].sudo().create(
                    {
                        'task_id':task.id,
                        'date_assign':fields.Datetime.now(),
                        'hrudfcatform_id':row.id,
                        'name':row.employee_id.name,
                        'state':'overdate',
                        'company_id':row.company_id.id,
                        'description':txt,
                        'actiontype':'1',

                    })
                work_note = work_note + txt
            # -----------------------------上面是查询人相关资格有效－－－－－－－－－－－－－－－－－－－－－－
            # =============================下面是外协单位人员资格＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
            udfrows = self.env["contact.udfcateform"].search(domain1)
            for row in udfrows:
                name = row.name
                udfval = row.udfval
                empnm =  row.partner_id.name
                txt = f"\n检查对象：{empnm}，证书名：{name}，编码：{udfval},风险类型：过期"
                self.env['safetyguardmain.actiontaskline'].sudo().create(
                    {
                        'task_id':task.id,
                        'date_assign':fields.Datetime.now(),
                        'partnerudfcatform_id':row.id,
                        'name':row.partner_id.name,
                        'state':'overdate',
                        'company_id':row.company_id.id,
                        'description':txt,
                        'actiontype':'1',

                    })
                work_note = work_note + txt
            # =============================下面是设备资格＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
            udfrows = self.env["maintenance.udfcateform"].search(domain1)
            for row in udfrows:
                name = row.name
                udfval = row.udfval
                empnm =  row.equipment_id.name
                txt = f"\n检查对象：{empnm}，证书名：{name}，编码：{udfval},风险类型：过期"
                self.env['safetyguardmain.actiontaskline'].sudo().create(
                    {
                        'task_id':task.id,
                        'date_assign':fields.Datetime.now(),
                        'maintenceudfcatform_id':row.id,
                        'name':row.equipment_id.name,
                        'state':'overdate',
                        'company_id':row.company_id.id,
                        'description':txt,
                        'actiontype':'1',

                    })
                work_note = work_note + txt
            # 更新内容＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
            task.write({'work_note':work_note})

       
    def action_manual_save(self):
        self.process_data()  
            
    @api.model
    def _cron_inspect_routine_safety(self):
        """ 

        """
        today = fields.Date.today()
        domain = [('active', '=', True), ('company_id', 'in', self.env.companies.ids)]

        work_note = '本次检查多少人，多少设备'
        res=self.env['safetyguardmain.actiontask'].sudo().create({'name':'日常检查','start_time':today,'work_note':work_note,'state':'done'})
        if res:
            res.process_data()
            # hrudfcatform_id
            # domain1 = Domain.AND(
            #     [
            #         Domain("date_warnflag", "=", True),
            #         Domain.OR(
            #             [
            #                 Domain("date_end", "!=", False),
            #                 Domain("date_end", "<", today),
            #             ],
            #         ),
            #     ],
            # )
            # udfrows = self.env["hr.udfcateform"].search(domain1)
            # for row in udfrows:
            #     name = row.name
            #     udfval = row.udfval
            #     txt = f"证书名：{name}，编码：{udfval},风险类型：过期"
            #     self.env['safetyguardmain.actiontaskline'].sudo().create(
            #         {
            #             'task_id':res.id,
            #             'date_assign':fields.Datetime.now(),
            #             'hrudfcatform_id':row.id,
            #             'name':row.employee_id.name,
            #             'state':'overdate',
            #             'company_id':row.company_id.id,
            #             'description':txt,
            #             'actiontype':'1',

            #         })
            # -----------------------------上面是查询人相关资格有效－－－－－－－－－－－－－－－－－－－－－－

            








class SafetyguardmainActiontaskline(models.Model):
    _name = 'safetyguardmain.actiontaskline'
    _description = "检查任务明细"
    _explanation = "."
    _date_name = "date_assign"
    

  
    company_id = fields.Many2one('res.company', string='公司', default=lambda self: self.env.company)

    task_id = fields.Many2one('safetyguardmain.actiontask', string='检查任务', store=True)

    active = fields.Boolean(default=True, export_string_translation=False)

    date_assign = fields.Datetime(string='检查时间', copy=False, readonly=True)

    name = fields.Char(string='标题', tracking=1, required=True, index='trigram', copy=True)
    description = fields.Html(string='内容', sanitize_attributes=False)

    hrudfcatform_id = fields.Many2one('hr.udfcateform', string='姓名',        store=True)
    employee_id = fields.Many2one(related='hrudfcatform_id.employee_id', string="姓名", store=True)
    
    partnerudfcatform_id = fields.Many2one('contact.udfcateform', string='姓名',        store=True)
   
    partner_id = fields.Many2one(related='partnerudfcatform_id.partner_id', string="姓名", store=True)

    maintenceudfcatform_id = fields.Many2one('maintenance.udfcateform', string='设备名',store=True)
    equipment_id = fields.Many2one(related='maintenceudfcatform_id.equipment_id', string="设备名", store=True)


    state = fields.Selection(
        selection=[('normal', '正常'), ('overdate', '过期')],
        string='状态', default='normal')


    actiontype = fields.Selection(
        selection=[('1', '人－职工'), ('2', '人－劳务人员'), ('3', '机')],
        string='类型', default='1')