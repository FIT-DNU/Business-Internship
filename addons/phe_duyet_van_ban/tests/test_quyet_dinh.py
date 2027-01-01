from odoo.addons.mail.tests.common import mail_new_test_user
from odoo.exceptions import UserError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged('post_install', '-at_install')
class TestQuyetDinh(TransactionCase):

    def setUp(self):
        super().setUp()
        self.van_thu = mail_new_test_user(
            self.env, 'pheduyet_vanthu', groups='phe_duyet_van_ban.group_van_thu'
        )
        self.nguoi_duyet = mail_new_test_user(
            self.env, 'pheduyet_nguoiduyet',
            groups='phe_duyet_van_ban.group_nguoi_duyet',
        )
        self.nhan_vien_thuong = mail_new_test_user(
            self.env, 'pheduyet_nhanvien', groups='base.group_user'
        )
        self.truong_don_vi = mail_new_test_user(
            self.env, 'pheduyet_truong', groups='base.group_user'
        )
        self.don_vi = self.env['don_vi'].create({
            'ma_don_vi': 'DV-TEST',
            'ten_don_vi': 'Đơn vị thử nghiệm',
        })
        self.truong = self.env['nhan_vien'].create({
            'ma_dinh_danh': 'NV-PHE-DUYET-TEST',
            'ho_ten_dem': 'Nguyễn Văn',
            'ten': 'Trưởng',
            'ngay_sinh': '1990-01-01',
            'user_id': self.truong_don_vi.id,
        })
        self.don_vi.truong_don_vi_id = self.truong
        self.van_ban = self.env['van_ban_den'].create({
            'so_van_ban_den': 'DEN-TEST',
            'ten_van_ban': 'Công văn kiểm thử',
            'so_hieu_van_ban': 'QD-TEST',
            'noi_gui_den': 'Đơn vị gửi thử nghiệm',
        })
        self._ma_counter = 0

    def _tao_quyet_dinh(self, so_ban=1, han=False, co_truong=True):
        self._ma_counter += 1
        if not co_truong:
            self.don_vi.truong_don_vi_id = False
        phien_ban = self.env['phe_duyet.phien_ban'].create({
            'van_ban_id': self.van_ban.id,
            'so_ban': so_ban,
            'noi_dung': 'Nội dung phiên bản %s' % so_ban,
        })
        quyet_dinh = self.env['phe_duyet.quyet_dinh'].create({
            'ma_qd': 'QD-TEST-%s' % self._ma_counter,
            'phien_ban_id': phien_ban.id,
            'don_vi_id': self.don_vi.id,
            'cong_viec': 'Thực hiện công việc kiểm thử',
            'han': han,
            'cau_nguon': 'Căn cứ công văn kiểm thử',
        })
        quyet_dinh.with_user(self.van_thu).action_trinh_duyet()
        return phien_ban, quyet_dinh

    def _duyet(self, quyet_dinh):
        quyet_dinh.with_user(self.nguoi_duyet).action_duyet()

    def test_tra_lai_roi_duyet_ban_hai(self):
        phien_ban_1, quyet_dinh_1 = self._tao_quyet_dinh(so_ban=1)
        with self.assertRaises(UserError):
            quyet_dinh_1.with_user(self.nguoi_duyet).action_tra_lai()
        quyet_dinh_1.with_user(self.nguoi_duyet).write({
            'ly_do_tra': 'Bổ sung nội dung trước khi trình lại.',
        })
        quyet_dinh_1.with_user(self.nguoi_duyet).action_tra_lai()
        self.assertEqual(phien_ban_1.trang_thai, 'tra_lai')
        self.assertFalse(quyet_dinh_1.task_id)

        phien_ban_2, quyet_dinh_2 = self._tao_quyet_dinh(so_ban=2)
        self._duyet(quyet_dinh_2)
        self.assertEqual(phien_ban_2.trang_thai, 'da_duyet')
        self.assertEqual(quyet_dinh_2.trang_thai, 'cho_chuyen')
        self.assertEqual(quyet_dinh_1.trang_thai, 'tra_lai')

    def test_mat_phan_hoi_gui_lai_tra_task_cu(self):
        _phien_ban, quyet_dinh = self._tao_quyet_dinh(
            so_ban=1, han='2027-03-15'
        )
        self._duyet(quyet_dinh)
        quyet_dinh.with_user(self.nguoi_duyet).write({
            'sim_mat_phan_hoi': True,
        })

        quyet_dinh.with_user(self.nguoi_duyet).action_chuyen_viec()
        task_id_dau_tien = quyet_dinh.task_id.id
        self.assertTrue(task_id_dau_tien)
        self.assertEqual(quyet_dinh.trang_thai, 'cho_chuyen')

        ket_qua_gui_lai = quyet_dinh.with_user(
            self.nguoi_duyet
        ).action_chuyen_viec()
        self.assertEqual(ket_qua_gui_lai.get('res_id'), task_id_dau_tien)
        self.assertEqual(quyet_dinh.trang_thai, 'da_giao')
        self.assertEqual(quyet_dinh.task_id.ma_viec, 'CV-TEST-1')
        self.assertEqual(
            self.env['project.task'].sudo().search_count([
                ('quyet_dinh_id', '=', quyet_dinh.id),
            ]),
            1,
        )

        ket_qua_tra_cuu = quyet_dinh.with_user(
            self.nguoi_duyet
        ).action_tra_ket_qua()
        self.assertEqual(ket_qua_tra_cuu.get('res_id'), task_id_dau_tien)

    def test_don_vi_thieu_truong_hoac_tai_khoan_khong_duoc_duyet(self):
        _phien_ban, quyet_dinh = self._tao_quyet_dinh(
            so_ban=1, co_truong=False
        )
        with self.assertRaises(UserError):
            self._duyet(quyet_dinh)
        self.assertEqual(quyet_dinh.trang_thai, 'nhap')

        self.don_vi.truong_don_vi_id = self.truong
        self.truong.user_id = False
        with self.assertRaises(UserError):
            self._duyet(quyet_dinh)
        self.assertEqual(quyet_dinh.trang_thai, 'nhap')

    def test_khong_co_han_thi_task_de_trong_han(self):
        _phien_ban, quyet_dinh = self._tao_quyet_dinh(so_ban=1, han=False)
        self._duyet(quyet_dinh)
        quyet_dinh.with_user(self.nguoi_duyet).action_chuyen_viec()
        self.assertFalse(quyet_dinh.task_id.date_deadline)

    def test_quyet_dinh_ban_cu_khong_duoc_dung_cho_ban_moi(self):
        _phien_ban_1, quyet_dinh_1 = self._tao_quyet_dinh(so_ban=1)
        _phien_ban_2, _quyet_dinh_2 = self._tao_quyet_dinh(so_ban=2)

        with self.assertRaises(UserError):
            self._duyet(quyet_dinh_1)
        with self.assertRaises(UserError):
            quyet_dinh_1.write({'phien_ban_id': _phien_ban_2.id})

    def test_nguoi_khong_co_quyen_khong_the_duyet_hoac_chuyen(self):
        _phien_ban, quyet_dinh = self._tao_quyet_dinh(so_ban=1)

        with self.assertRaises(UserError):
            quyet_dinh.with_user(self.nhan_vien_thuong).action_duyet()
        with self.assertRaises(UserError):
            quyet_dinh.with_user(self.nhan_vien_thuong).action_trinh_duyet()
        with self.assertRaises(UserError):
            quyet_dinh.with_user(self.nhan_vien_thuong).action_tra_lai()
        with self.assertRaises(UserError):
            quyet_dinh.with_user(self.nhan_vien_thuong).action_chuyen_viec()
        with self.assertRaises(UserError):
            quyet_dinh.with_user(self.nhan_vien_thuong).write({
                'trang_thai': 'cho_chuyen',
            })
