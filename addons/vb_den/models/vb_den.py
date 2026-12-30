from odoo import fields, models


class VbDen(models.Model):
    _name = "vb.den"
    _description = "Sổ văn bản đến"

    so_hieu = fields.Char(required=True)
    co_quan = fields.Char(required=True)
    nam = fields.Integer(required=True)
    ngay_ky = fields.Date()
    ngay_nhan = fields.Date()
    version_ids = fields.One2many("vb.den.version", "van_ban_id")

    _unique_van_ban = models.Constraint(
        "UNIQUE(co_quan, so_hieu, nam)",
        "Văn bản đã tồn tại theo cơ quan + số + năm.",
    )


class VbDenVersion(models.Model):
    _name = "vb.den.version"
    _description = "Phiên bản văn bản đến"

    van_ban_id = fields.Many2one("vb.den", required=True, ondelete="cascade")
    so_ban = fields.Integer(required=True, default=1)
    tep = fields.Binary(attachment=True)
    tep_ten = fields.Char()
    noi_dung = fields.Text()
    state = fields.Selection(
        [("nhap", "Nháp"), ("cho_duyet", "Chờ duyệt"),
         ("da_duyet", "Đã duyệt"), ("tra_lai", "Trả lại")],
        default="nhap", required=True,
    )
    ly_do_tra = fields.Text()
    viec = fields.Char()
    don_vi_id = fields.Many2one("hr.department")
    han = fields.Date()
    nguoi_duyet_id = fields.Many2one("res.users")
    ngay_duyet = fields.Datetime()
    ai_viec = fields.Char()
    ai_don_vi_id = fields.Many2one("hr.department")
    ai_han = fields.Date()
    ai_cau_nguon = fields.Text()
    ai_ket_qua_goc = fields.Text()

    _unique_phien_ban = models.Constraint(
        "UNIQUE(van_ban_id, so_ban)",
        "Số bản đã tồn tại cho văn bản này.",
    )


class VbQuyetDinh(models.Model):
    _name = "vb.quyet.dinh"
    _description = "Quyết định phê duyệt văn bản đến"

    ma = fields.Char(required=True)
    version_id = fields.Many2one("vb.den.version", required=True)
    task_id = fields.Many2one("project.task")
    nguoi_phu_trach_id = fields.Many2one("res.users")
    state = fields.Selection(
        [("cho_chuyen", "Chờ chuyển"), ("da_giao", "Đã giao")],
        default="cho_chuyen", required=True,
    )

    _unique_ma = models.Constraint("UNIQUE(ma)", "Mã quyết định đã tồn tại.")
    _unique_version = models.Constraint(
        "UNIQUE(version_id)", "Phiên bản đã có quyết định."
    )





class VbLichSu(models.Model):

    _name = "vb.lich.su"

    _description = "Lịch sử văn bản đến"



    van_ban_id = fields.Many2one("vb.den")

    version_id = fields.Many2one("vb.den.version")

    nguoi_id = fields.Many2one("res.users")

    thoi_diem = fields.Datetime()

    hanh_dong = fields.Char()

    ly_do = fields.Text()

    gia_tri_cu = fields.Text()

    gia_tri_moi = fields.Text()






class VbLichSu(models.Model):

    _name = "vb.lich.su"

    _description = "Lịch sử văn bản đến"



    van_ban_id = fields.Many2one("vb.den")

    version_id = fields.Many2one("vb.den.version")

    nguoi_id = fields.Many2one("res.users")

    thoi_diem = fields.Datetime()

    hanh_dong = fields.Char()

    ly_do = fields.Text()

    gia_tri_cu = fields.Text()

    gia_tri_moi = fields.Text()

