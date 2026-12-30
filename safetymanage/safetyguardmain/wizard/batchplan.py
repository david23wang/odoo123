
from odoo import api, exceptions, fields, models, modules, _

from odoo.fields import Domain
from odoo.tools import float_compare, float_round


class SafetyguardmainImportplan(models.TransientModel):
    _name = "safetyguardmain.importplan"

    plans = fields.Many2many(comodel_name="safetyguardmain.constructionplan" )
    items = fields.One2many(
        comodel_name="safetyguardmain.importplan.items",
        inverse_name="wizard_id",
    )

    def create_items(self):
        for wizard in self:
            for plan in wizard.plans:
                self.env["safetyguardmain.importplan.items"].create(
                    {"wizard_id": wizard.id, "plan_id": plan.id}
                )
        view = self.env.ref("safetyguardmain.view_import_plan2")
        return {
            "type": "ir.actions.act_window",
            "res_model": self._name,
            "view_type": "form",
            "view_mode": "form",
            "views": [(view.id, "form")],
            "target": "new",
            "res_id": self.id,
            "context": self.env.context,
        }



    def select_plans(self):
        self.ensure_one()

        so_obj = self.env["safetyguardmain.plantp"]
        for wizard in self:
            plantp = so_obj.browse(self.env.context.get("active_id", False))

            if plantp:
                for item in wizard.items:
                    vals = {'plantp_id': plantp.id,'plan_id':item.plan_id.id}
                    if vals:
                        self.env["safetyguardmain.plantpline"].create(vals)
                        # plantp.mapped("plantpline_ids")

        return {"type": "ir.actions.act_window_close"}


class SafetyguardmainImportplanItem(models.TransientModel):
    _name = "safetyguardmain.importplan.items"

    wizard_id = fields.Many2one(string="Wizard", comodel_name="safetyguardmain.importplan")
    plan_id = fields.Many2one(
        string="施工计划", comodel_name="safetyguardmain.constructionplan", required=True, domain=[('state','=','sent')]
    )
