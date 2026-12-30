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

from odoo import api, fields, models


class KfaddonPlanOrder(models.Model):
    _name = 'kfaddon.plan.order'
    _description = '计划单'
    _inherit = ['product.catalog.mixin']

    name = fields.Char(string='单号', required=True)
    partner_id = fields.Many2one('res.partner', string='客户')
    line_ids = fields.One2many(
        'kfaddon.plan.order.line',
        'order_id',
        string='明细',
    )
    state = fields.Integer(string='Color Index', export_string_translation=False)

    color = fields.Integer(string='Color Index', export_string_translation=False)
    company_id = fields.Many2one('res.company', required=True,  default=lambda self: self.env.company)
    active = fields.Boolean('Active',  default=True, store=True, readonly=False)

    def _update_order_line_info(self, product, quantity, uom, child_field, **kwargs):
        """目录里设置数量时，更新或创建明细行，返回当前数量"""
        self.ensure_one()

        # child_field 是 One2many 字段名，如 'line_ids'
        if not child_field or child_field not in self._fields:
            return 0

        lines = self[child_field]
        line = lines.filtered(lambda l: l.product_id == product)[:1]

        if line:
            line.write({
                'quantity': quantity,
                'uom_id': uom.id if uom else line.uom_id.id,
            })
        elif quantity > 0:
            vals = {
                'product_id': product.id,
                'quantity': quantity,
            }
            if uom:
                vals['uom_id'] = uom.id
            # 明细行的父字段名，按你的模型改，如 'order_id'
            vals['order_id'] = self.id
            self.env['kfaddon.plan.order.line'].create(vals)

        return quantity


    def action_add_from_catalog(self):
        """转发到 mixin 的目录动作，带上当前单据上下文"""
        self.ensure_one()
        return super(
                KfaddonPlanOrder,
                self.with_context(child_field='line_ids')
        ).action_add_from_catalog()






class KfaddonPlanOrderLine(models.Model):
    _name = 'kfaddon.plan.order.line'
    _description = '计划单明细'

    order_id = fields.Many2one(
        'kfaddon.plan.order',
        string='计划单',
        ondelete='cascade',
        index=True,
    )
    product_id = fields.Many2one(
        'product.product',
        string='产品',
        required=True,
    )
    color = fields.Integer(string='Color Index', export_string_translation=False)
    company_id = fields.Many2one('res.company', required=True,  default=lambda self: self.env.company)
    active = fields.Boolean('Active',  default=True, store=True, readonly=False)
    quantity = fields.Float(string='数量', default=1.0)
    def action_add_from_catalog(self):
        order = self.env['kfaddon.plan.order'].browse(
            self.env.context.get('order_id')
        )
        return order.action_add_from_catalog()
    uom_id = fields.Many2one(
        'uom.uom',
        string='单位',
        default=lambda self: self._default_uom_id(),
    )

    @api.model
    def _default_uom_id(self):
        return self.env.ref('uom.product_uom_unit', raise_if_not_found=False)

class KfaddonDemo(models.Model):
    _name = 'kfaddon.demo'
    _order = 'id desc'

    # ---------- 基本信息 ----------
    name = fields.Char(string='标题', required=True)
    signature = fields.Binary(string='Signature',copy=False, attachment=True)
    