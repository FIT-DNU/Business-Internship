"""Bản tạm cho các phần nền tảng do thành viên khác phụ trách.

Các định nghĩa này sẽ được thay bằng phần tích hợp chính thức khi nhóm ghép mã.
"""
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class DonVi(models.Model):
    _inherit = 'don_vi'

    truong_don_vi_id = fields.Many2one(
        'nhan_vien', string='Trưởng đơn vị', ondelete='restrict'
    )


class NhanVien(models.Model):
    _inherit = 'nhan_vien'

    user_id = fields.Many2one(
        'res.users', string='Tài khoản Odoo', ondelete='set null'
    )


class PhienBan(models.Model):
    _name = 'phe_duyet.phien_ban'
    _description = 'Phiên bản văn bản trình duyệt'
    _order = 'van_ban_id, so_ban desc, id desc'

    van_ban_id = fields.Many2one(
        'van_ban_den', string='Văn bản đến', required=True, ondelete='cascade',
        index=True,
    )
    so_ban = fields.Integer(string='Số bản', required=True, default=1)
    noi_dung = fields.Text(string='Nội dung văn bản')
    trang_thai = fields.Selection(
        [
            ('nhap', 'Nháp'),
            ('cho_duyet', 'Chờ duyệt'),
            ('tra_lai', 'Trả lại'),
            ('da_duyet', 'Đã duyệt'),
        ], string='Trạng thái', required=True, default='nhap', index=True,
        copy=False,
    )
    ly_do_tra = fields.Text(string='Lý do trả lại')

    _so_ban_positive = models.Constraint(
        'CHECK(so_ban > 0)', 'Số bản phải lớn hơn 0.'
    )
    _van_ban_so_ban_unique = models.Constraint(
        'UNIQUE(van_ban_id, so_ban)', 'Số bản phải duy nhất trong một văn bản.'
    )

    @api.model_create_multi
    def create(self, vals_list):
        if 'default_trang_thai' in self.env.context or any(
            'trang_thai' in vals for vals in vals_list
        ):
            raise UserError(_('Không được tự đặt trạng thái phiên bản khi tạo.'))
        return super().create(vals_list)

    def write(self, vals):
        if 'trang_thai' in vals:
            raise UserError(_('Chỉ thao tác phê duyệt được đổi trạng thái phiên bản.'))
        return super().write(vals)

    def _workflow_write(self, vals):
        return super(PhienBan, self).write(vals)
