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
from odoo.exceptions import UserError





_logger = logging.getLogger(__name__)




class SafetyguardmainPlantp(models.Model):
    _name = 'safetyguardmain.plantp'
    _description = '计划集'


    name = fields.Char('标题')
    planno = fields.Char(string='计划集编码',readonly=True)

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
        ('sent', '审批'),
        ('approved', '签发'),

        ('cancel', '取消')
    ], string='状态', readonly=True, index=True, copy=False, default='draft', tracking=True)
    signature = fields.Binary(string='签名',copy=False, attachment=True)
    signdatetime = fields.Datetime(string='签发时间')

    # ------------------------------------------------------------
    # ACTIONS
    # ------------------------------------------------------------
    def action_send_audit(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("safetyguardmain.action_send_auditwin")
        action['context'] = {
        'default_plantp_id': self.id,
                'default_admin_flag':True,

        # 其他需要的默认值或过滤条件
        }
        return action
    #====================签发 
    def action_qianfa_audit(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("safetyguardmain.action_qianfa_win")
        action['context'] = {
        'default_plantp_id': self.id,
        'default_nodename':'签发节点',
        'default_admin_flag':True,
        # 其他需要的默认值或过滤条件
        }
        return action



    def button_submit(self):
        # 提交，修改所有计划,计划进入汇集状态，计划集进行审批状态
        for task in self:
            self.write({'state': 'sent'})
            for line in task.plan_ids:
                line.write({'state':'linked'})
        return {}

    def button_reset(self):
        # 计划进入发送状态，计划集进行草稿状态

        for task in self:
            self.write({'state': 'draft'})

            for line in task.plan_ids:
                line.write({'state':'sent'})
        return {}
    # =========================================================================================

    
    plantpauditline_ids = fields.One2many('safetyguardmain.plantpauditline', 'plantp_id', string="计划明细")

    plan_ids = fields.Many2many('safetyguardmain.constructionplan', string='施工计划',  

        )


    signdatetime = fields.Datetime(string='签发时间',)

    @api.depends('plan_ids')
    def _compute_int_plancount(self):
        for rec in self:
            rec.int_plancount = len(rec.plan_ids)


    int_plancount = fields.Integer(string='计划数量', compute='_compute_int_plancount', store=True)


    # =================================
    @api.model
    def _default_plantp_id(self):
        return self.env['safetyguardmain.plantp'].search(
            [], order='create_date desc, id desc', limit=1
        )

    pre_plantp_id =fields.Many2one('safetyguardmain.plantp',string="上一个计划", default=lambda self: self._default_plantp_id())

    # ==================================================ORM==================================================================
    @api.model_create_multi
    def create(self, vals_list):
        # for vals in vals_list:
            # 这个已经  签发时，才生成代码
            # if not vals.get('planno'):
            #     year, week, _ = date.today().isocalendar()
            #     seq_num = self.env['ir.sequence'].next_by_code('safetymanage.plantp')
            #     vals['planno'] = f"{year}{week:02d}-{seq_num}"
            #     vals['name'] = vals['planno']
        return super().create(vals_list)



    def write(self, vals):
        
        admin_flag = self.env.context.get('default_admin_flag')

        if not admin_flag:
            for rec in self:
                if rec.state !='draft':
                   raise UserError('只有草稿状态才能编辑')
        return super().write(vals)

    def unlink(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError('只有草稿状态才能删除')
        return super().unlink()


# class SafetyguardmainPlantpline(models.Model):
#     _name = 'safetyguardmain.plantpline'
#     _description = '计划分类明细'


#     plantp_id = fields.Many2one('safetyguardmain.plantp', string='计划分类', )
#     plan_id = fields.Many2one('safetyguardmain.constructionplan', string='施工计划',  
#         domain=[('state','=','sent')]

#         )

#     signature = fields.Binary(string='签名',related="plantp_id.signature", store=True, attachment=True)



class SafetyguardmainPlantpauitline(models.Model):
    _name = 'safetyguardmain.plantpauditline'
    _description = '计划分类审批明细'
    _order = " id desc"



    company_id = fields.Many2one('res.company', 'Company', required=True, index=True, default=lambda self: self.env.company.id)

    plantp_id = fields.Many2one('safetyguardmain.plantp', string='计划分类', )
    nodename = fields.Char(default='节点',string="审批节点")
    state = fields.Selection([
            ('todo', '待办'),

            ('finish', '完成'),

            ('cancel', '取消')
        ], string='状态', readonly=False, index=False, copy=False, default='todo')

    auitstate = fields.Selection([
               ('agree', '同意'),
            ('disagee', '不同意'),
            ('keep', '保留'),

        ], string='节点意见', default='agree',tracking=True)

    auittxt = fields.Html(string="内容", default="同意")
    signature = fields.Binary(string='签名',copy=False, attachment=True)
    signdatetime = fields.Datetime(string='签发时间',default=fields.Datetime.now()  )

    @api.model_create_multi
    def create(self, vals_list):
        nodename = self.env.context.get('nodename')
        for vals in vals_list:
            if nodename:
                vals['nodename'] = nodename
        return super().create(vals_list)

    # =============================action==============================

    def action_qianfa(self):
        for task in self:

            if not task.plantp_id:
                continue
            # 下面是更新归 集的计划，更新状态
            for line in task.plantp_id.plan_ids:
                vals = {'state': 'approved'}
                
                vals['constructionplanno'] = self.env['ir.sequence'].next_by_code(
                        'safetymanage.constructionplan'
                    )
                vals["plantp_id"]= task.plantp_id.id
                vals["signature"]= task.signature
                vals["signdatetime"]=task.signdatetime

                line.write(vals)

            for line in task.plantp_id:
                           
                year, week, _ = date.today().isocalendar()
                seq_num = self.env['ir.sequence'].next_by_code('safetymanage.plantp')
                planno = f"{year}{week:02d}-{seq_num}"
            
                line.write({'state':'approved','planno':planno,'name':planno,'signature':task.signature})

        return {"type": "ir.actions.act_window_close"}
