from odoo import fields, models


class VbDashboard(models.TransientModel):
    _name = "vb.dashboard"
    _description = "Bảng điều khiển văn bản đến"

    tu_ngay = fields.Date()
    den_ngay = fields.Date()
    nguoi_phu_trach_id = fields.Many2one("res.users")
