from odoo import fields, models


class ProjectTask(models.Model):
    _inherit = "project.task"

    vb_version_id = fields.Many2one("vb.den.version")
    vb_quyet_dinh_id = fields.Many2one("vb.quyet.dinh")
    vb_ma_quyet_dinh = fields.Char()
    vb_ma_cong_viec = fields.Char()
