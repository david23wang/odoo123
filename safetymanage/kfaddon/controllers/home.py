# Part of Odoo. See LICENSE file for full copyright and licensing details.




import io
import json

# from docx import Document
# from docx.shared import Pt

from odoo import http
from odoo.http import request


class DocxExport(http.Controller):
    @http.route("/kfaddon/export/docx", type="http", auth="user", csrf=False)
    def export_docx(self, model, ids="false", domain="[]", context="{}"):
        # ids = json.loads(ids or "false")
        # domain = json.loads(domain or "[]")
        # ctx = json.loads(context or "{}")

        # Model = request.env[model].with_context(ctx)
        # # 有选中就按 id，否则按当前过滤条件（和原生 Export 的语义一致）
        # records = Model.browse(ids) if ids else Model.search(domain)
        # records = records.exists()
        # if not records:
        #     return request.make_response("No record to export", status=400)

        # field_names = ["name"]  # ← 换成你要导出的字段
        # labels = [records._fields[f].string for f in field_names]
        # # export_data 会把 m2o/date/selection 都格式化成字符串，省掉自己判断类型
        # rows = records.export_data(field_names)["datas"]

        # doc = Document()
        # doc.add_heading(f"{Model._description} ({len(records)})", level=0)

        # table = doc.add_table(rows=1, cols=len(field_names))
        # table.style = "Table Grid"
        # for cell, label in zip(table.rows[0].cells, labels):
        #     cell.text = label
        #     for run in cell.paragraphs[0].runs:
        #         run.bold = True
        #         run.font.size = Pt(10)

        # for values in rows:
        #     cells = table.add_row().cells
        #     for cell, value in zip(cells, values):
        #         cell.text = "" if value is False or value is None else str(value)

        # buffer = io.BytesIO()
        # doc.save(buffer)

        return request.make_response(
            buffer.getvalue(),
            headers=[
                ("Content-Type",
                 "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
                ("Content-Disposition", 'attachment; filename="export.docx"'),
            ],
        )
