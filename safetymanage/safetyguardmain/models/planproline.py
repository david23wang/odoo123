from collections import defaultdict
from datetime import timedelta

from markupsafe import Markup

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.fields import Command, Domain
from odoo.tools import float_compare, float_is_zero, float_round, format_date, frozendict, groupby



class SafetyguardmainConstructionplanProline(models.Model):
    _name = 'safetyguardmain.constructionplan.proline'
    _description = '施工计划－料列表'
    _explanation = "施工计划相关人机料管理，料信息."

    plan_id = fields.Many2one('safetyguardmain.constructionplan', string='施工计划',  ondelete='restrict', index=True, check_company=True )
    company_id = fields.Many2one(
        related="plan_id.company_id", store=True, index=True, precompute=True
    )

    sequence = fields.Integer(string="Sequence", default=10)
    def _domain_product_id(self):
        return ['&',('type', '=', 'consu'),'|', ('sale_ok', '=', True), ('purchase_ok', '=', True)]


    # Generic configuration fields
    product_id = fields.Many2one(
        comodel_name="product.product",
        string="产品",
        change_default=True,
        ondelete="restrict",
        index="btree_not_null",
        domain=lambda self: self._domain_product_id(),
        check_company=True,
    )
    product_template_id = fields.Many2one(
        string="Product Template",
        comodel_name="product.template",
        compute="_compute_product_template_id",
        readonly=False,
        search="_search_product_template_id",
        # previously related='product_id.product_tmpl_id'
        # not anymore since the field must be considered editable for product configurator logic
        # without modifying the related product_id when updated.
        # magic way to make sure the domain integrates the check_company _domain_product_id logics
        # despite not being a check_company=True field
        domain=lambda self: self._fields["product_id"]._description_domain(self.env),
    )    

    product_qty = fields.Float(string='数量', default=1, digits='数量', required=True)
    uom_id = fields.Many2one(related="product_id.uom_id", store=True, string='单位',  ondelete='restrict')
    color = fields.Integer(related="product_id.color", string='Color Index')
    default_code = fields.Char(related="product_id.default_code", string='内部码', store=True)
    barcode = fields.Char(related="product_id.barcode",
        string="条码",

        store=True,
    )

    @api.depends("product_id")
    def _compute_product_template_id(self):
        for line in self:
            line.product_template_id = line.product_id.product_tmpl_id

    def _search_product_template_id(self, operator, value):
        if operator in Domain.NEGATIVE_OPERATORS:
            return NotImplemented
        domain = Domain("product_id.product_tmpl_id", operator, value)
        if operator == 'in' and False in value:  # relation may be falsy
            domain |= Domain('product_id', '=', False)
        return domain
