from odoo.addons.mail.tests.common import mail_new_test_user
from odoo.exceptions import UserError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged('post_install', '-at_install')
class TestVbQuyetDinh(TransactionCase):

    def setUp(self):
        super().setUp()
        self.van_thu = mail_new_test_user(
            self.env, 'vbden_vanthu', groups='vb_den.group_vb_van_thu'
        )
        self.nguoi_duyet = mail_new_test_user(
            self.env, 'vbden_nguoiduyet', groups='vb_den.group_vb_nguoi_duyet'
        )
        self.truong_user = mail_new_test_user(
            self.env, 'vbden_truong', groups='vb_den.group_vb_truong_don_vi'
        )
        self.don_vi = self.env['hr.department'].create({
            'name': 'Đơn vị kiểm thử',
        })
        self.truong = self.env['hr.employee'].create({
            'name': 'Trưởng đơn vị kiểm thử',
            'user_id': self.truong_user.id,
            'department_id': self.don_vi.id,
        })
        self.don_vi.manager_id = self.truong
        self.van_ban = self.env['vb.den'].create({
            'so_hieu': 'CV-TEST',
            'co_quan': 'Đơn vị gửi thử nghiệm',
            'nam': 2027,
        })

    def _tao_phien_ban(self, so_ban=1, han=False, co_truong=True):
        if not co_truong:
            self.don_vi.manager_id = False
        version = self.env['vb.den.version'].create({
            'van_ban_id': self.van_ban.id,
            'so_ban': so_ban,
            'viec': 'Thực hiện công việc kiểm thử',
            'don_vi_id': self.don_vi.id,
            'han': han,
            'noi_dung': 'Nội dung phiên bản %s' % so_ban,
            'ai_cau_nguon': 'Căn cứ công văn kiểm thử',
        })
        version.with_user(self.van_thu).action_trinh_duyet()
        return version

    def _duyet(self, version):
        version.with_user(self.nguoi_duyet).action_duyet()
        return version.quyet_dinh_ids

    def test_tra_lai_roi_duyet_ban_hai(self):
        version_1 = self._tao_phien_ban(so_ban=1)
        with self.assertRaises(UserError):
            version_1.with_user(self.nguoi_duyet).action_tra_lai()
        version_1.with_user(self.nguoi_duyet).write({
            'ly_do_tra': 'Bổ sung nội dung trước khi trình lại.',
        })
        version_1.with_user(self.nguoi_duyet).action_tra_lai()
        self.assertEqual(version_1.state, 'tra_lai')
        self.assertFalse(version_1.quyet_dinh_ids)

        version_2 = self._tao_phien_ban(so_ban=2)
        decision = self._duyet(version_2)
        self.assertEqual(version_2.state, 'da_duyet')
        self.assertEqual(decision.state, 'cho_chuyen')
        self.assertEqual(version_1.state, 'tra_lai')

    def test_mat_phan_hoi_gui_lai_tra_task_cu(self):
        version = self._tao_phien_ban(so_ban=1, han='2027-03-15')
        decision = self._duyet(version)
        decision.with_user(self.nguoi_duyet).write({'sim_mat_phan_hoi': True})

        decision.with_user(self.nguoi_duyet).action_chuyen_viec()
        task_id_dau_tien = decision.task_id.id
        self.assertTrue(task_id_dau_tien)
        self.assertEqual(decision.state, 'cho_chuyen')

        retry_result = decision.with_user(self.nguoi_duyet).action_chuyen_viec()
        self.assertEqual(retry_result.get('res_id'), task_id_dau_tien)
        self.assertEqual(decision.state, 'da_giao')
        self.assertEqual(decision.task_id.vb_ma_cong_viec, 'CV%s' % decision.ma[2:])
        self.assertEqual(
            self.env['project.task'].sudo().search_count([
                ('vb_quyet_dinh_id', '=', decision.id),
            ]),
            1,
        )

        result_action = decision.with_user(
            self.nguoi_duyet
        ).action_tra_ket_qua()
        self.assertEqual(result_action.get('res_id'), task_id_dau_tien)

    def test_don_vi_thieu_truong_hoac_tai_khoan_khong_duoc_duyet(self):
        version = self._tao_phien_ban(so_ban=1, co_truong=False)
        with self.assertRaises(UserError):
            self._duyet(version)
        self.assertEqual(version.state, 'cho_duyet')

        self.don_vi.manager_id = self.truong
        self.truong.user_id = False
        with self.assertRaises(UserError):
            self._duyet(version)
        self.assertEqual(version.state, 'cho_duyet')

    def test_khong_co_han_thi_task_de_trong_han(self):
        version = self._tao_phien_ban(so_ban=1, han=False)
        decision = self._duyet(version)
        decision.with_user(self.nguoi_duyet).action_chuyen_viec()
        self.assertFalse(decision.task_id.date_deadline)

    def test_quyet_dinh_ban_cu_khong_duoc_dung_cho_ban_moi(self):
        version_1 = self._tao_phien_ban(so_ban=1)
        decision_1 = self._duyet(version_1)
        version_2 = self._tao_phien_ban(so_ban=2)

        with self.assertRaises(UserError):
            decision_1.with_user(self.nguoi_duyet).action_chuyen_viec()
        with self.assertRaises(UserError):
            decision_1.write({'version_id': version_2.id})

    def test_nguoi_khong_co_quyen_khong_the_duyet_hoac_chuyen(self):
        version = self._tao_phien_ban(so_ban=1)
        with self.assertRaises(UserError):
            version.with_user(self.van_thu).action_duyet()
        with self.assertRaises(UserError):
            version.with_user(self.van_thu).action_tra_lai()
        with self.assertRaises(UserError):
            version.with_user(self.van_thu).write({'state': 'da_duyet'})

        decision = self._duyet(version)
        with self.assertRaises(UserError):
            decision.with_user(self.van_thu).action_chuyen_viec()
        with self.assertRaises(UserError):
            decision.with_user(self.van_thu).action_tra_ket_qua()
        with self.assertRaises(UserError):
            decision.with_user(self.van_thu).write({'state': 'da_giao'})
