from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class QuyetDinh(models.Model):
    _name = 'phe_duyet.quyet_dinh'
    _description = 'Quyết định phê duyệt văn bản đến'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc, id desc'

    ma_qd = fields.Char(string='Mã quyết định', required=True, index=True, copy=False)
    phien_ban_id = fields.Many2one(
        'phe_duyet.phien_ban', string='Phiên bản', required=True,
        ondelete='restrict', index=True,
    )
    van_ban_id = fields.Many2one(
        related='phien_ban_id.van_ban_id', store=True, readonly=True,
        string='Văn bản đến', index=True,
    )
    phien_ban_trang_thai = fields.Selection(
        related='phien_ban_id.trang_thai', store=True, readonly=True,
        string='Trạng thái phiên bản',
    )
    so_van_ban_den = fields.Char(
        related='phien_ban_id.van_ban_id.so_van_ban_den', store=True,
        readonly=True, string='Số văn bản đến', index=True,
    )
    so_hieu_van_ban = fields.Char(
        related='phien_ban_id.van_ban_id.so_hieu_van_ban', store=True,
        readonly=True, string='Số công văn', index=True,
    )
    don_vi_id = fields.Many2one(
        'don_vi', string='Đơn vị nhận', required=True, ondelete='restrict',
        index=True,
    )
    cong_viec = fields.Text(string='Công việc', required=True, tracking=True)
    han = fields.Date(string='Hạn hoàn thành', tracking=True)
    cau_nguon = fields.Text(string='Câu căn cứ')
    ly_do_tra = fields.Text(string='Lý do trả lại', tracking=True)
    sim_mat_phan_hoi = fields.Boolean(
        string='Mô phỏng mất phản hồi',
        help='Lần chuyển đầu vẫn lưu nhiệm vụ nhưng để quyết định ở trạng thái Chờ chuyển.',
    )
    nguoi_nhan_id = fields.Many2one(
        'nhan_vien', string='Người nhận', ondelete='restrict', tracking=True
    )
    nguoi_duyet_id = fields.Many2one(
        'res.users', string='Người duyệt', readonly=True, copy=False,
        tracking=True,
    )
    ngay_duyet = fields.Datetime(string='Ngày duyệt', readonly=True, copy=False)
    task_id = fields.Many2one(
        'project.task', string='Nhiệm vụ đã giao', readonly=True, copy=False,
        ondelete='set null',
    )
    trang_thai = fields.Selection(
        [
            ('nhap', 'Nháp'),
            ('tra_lai', 'Trả lại'),
            ('cho_chuyen', 'Chờ chuyển'),
            ('da_giao', 'Đã giao'),
        ], string='Trạng thái', required=True, default='nhap', index=True,
        copy=False,
        tracking=True,
    )

    _ma_qd_unique = models.Constraint(
        'UNIQUE(ma_qd)', 'Mã quyết định phải là duy nhất.'
    )
    _phien_ban_unique = models.Constraint(
        'UNIQUE(phien_ban_id)', 'Mỗi phiên bản chỉ có một quyết định.'
    )

    @api.model_create_multi
    def create(self, vals_list):
        if 'default_trang_thai' in self.env.context or any(
            'trang_thai' in vals for vals in vals_list
        ):
            raise UserError(_('Không được tự đặt trạng thái quyết định khi tạo.'))
        return super().create(vals_list)

    def write(self, vals):
        if 'trang_thai' in vals:
            raise UserError(_('Chỉ thao tác phê duyệt được đổi trạng thái quyết định.'))
        if 'task_id' in vals:
            raise UserError(_('Liên kết nhiệm vụ chỉ được cập nhật khi chuyển việc.'))
        if 'phien_ban_id' in vals and any(
            decision.phien_ban_id.id != vals['phien_ban_id'] for decision in self
        ):
            raise UserError(_('Không thể đổi phiên bản gắn với quyết định đã tạo.'))
        return super().write(vals)

    def _workflow_write(self, vals):
        return super(QuyetDinh, self).write(vals)

    def _check_reviewer(self):
        if not self.env.user.has_group('phe_duyet_van_ban.group_nguoi_duyet'):
            raise UserError(_('Chỉ người duyệt mới được thực hiện thao tác này.'))

    def _check_is_latest_version(self):
        for decision in self:
            newer_version = self.env['phe_duyet.phien_ban'].search_count([
                ('van_ban_id', '=', decision.phien_ban_id.van_ban_id.id),
                ('so_ban', '>', decision.phien_ban_id.so_ban),
            ])
            if newer_version:
                raise UserError(_(
                    'Không thể xử lý quyết định cho bản cũ khi văn bản đã có bản mới.'
                ))

    def _get_unit_head(self):
        self.ensure_one()
        employee = self.don_vi_id.truong_don_vi_id
        if not employee or not employee.user_id:
            raise UserError(_('Đơn vị chưa có trưởng đơn vị kèm tài khoản Odoo.'))
        return employee

    def _lock_for_task_result(self):
        self.ensure_one()
        self.flush_recordset(['task_id', 'trang_thai'])
        self.env.cr.execute(
            'SELECT id FROM phe_duyet_quyet_dinh WHERE id = %s FOR UPDATE',
            [self.id],
        )
        self.invalidate_recordset(['task_id', 'trang_thai'])

    def _get_existing_task(self):
        self.ensure_one()
        task = self.env['project.task'].sudo().search(
            [('quyet_dinh_id', '=', self.id)], limit=1
        )
        if task:
            return task
        linked_task = self.task_id.sudo()
        return linked_task if linked_task.quyet_dinh_id == self else self.env['project.task']

    def _open_task(self, task):
        return {
            'type': 'ir.actions.act_window',
            'name': _('Nhiệm vụ'),
            'res_model': 'project.task',
            'view_mode': 'form',
            'res_id': task.id,
            'target': 'current',
        }

    def action_trinh_duyet(self):
        if not (
            self.env.user.has_group('phe_duyet_van_ban.group_van_thu')
            or self.env.user.has_group('phe_duyet_van_ban.group_nguoi_duyet')
        ):
            raise UserError(_('Bạn không có quyền trình quyết định.'))
        self._check_is_latest_version()
        for decision in self:
            if decision.trang_thai == 'da_giao':
                raise UserError(_('Quyết định này đã được giao việc.'))
            if decision.phien_ban_id.trang_thai not in ('nhap', 'tra_lai'):
                raise UserError(_('Chỉ phiên bản nháp hoặc đã trả lại mới được trình duyệt.'))
            decision._workflow_write({'ly_do_tra': False})
            decision.phien_ban_id._workflow_write({
                'trang_thai': 'cho_duyet', 'ly_do_tra': False,
            })
        return True

    def action_tra_lai(self):
        self._check_reviewer()
        for decision in self:
            if not decision.ly_do_tra or not decision.ly_do_tra.strip():
                raise ValidationError(_('Cần nhập lý do trả lại.'))
            if decision.task_id or decision.trang_thai in ('cho_chuyen', 'da_giao'):
                raise UserError(_('Chỉ có thể trả lại trước khi duyệt quyết định.'))
            self._check_is_latest_version()
            if decision.phien_ban_id.trang_thai != 'cho_duyet':
                raise UserError(_('Chỉ phiên bản đang chờ duyệt mới được trả lại.'))
            decision._workflow_write({'trang_thai': 'tra_lai'})
            decision.phien_ban_id._workflow_write({
                'trang_thai': 'tra_lai', 'ly_do_tra': decision.ly_do_tra,
            })
        return True

    def action_duyet(self):
        self._check_reviewer()
        self._check_is_latest_version()
        for decision in self:
            if decision.trang_thai not in ('nhap', 'tra_lai'):
                raise UserError(_('Quyết định không ở trạng thái có thể duyệt.'))
            if decision.phien_ban_id.trang_thai != 'cho_duyet':
                raise UserError(_('Chỉ phiên bản mới nhất đang chờ duyệt mới được duyệt.'))
            employee = decision._get_unit_head()
            decision._workflow_write({
                'trang_thai': 'cho_chuyen',
                'nguoi_nhan_id': employee.id,
                'nguoi_duyet_id': self.env.user.id,
                'ngay_duyet': fields.Datetime.now(),
                'ly_do_tra': False,
            })
            decision.phien_ban_id._workflow_write({
                'trang_thai': 'da_duyet', 'ly_do_tra': False,
            })
        return True

    def action_chuyen_viec(self):
        self._check_reviewer()
        Task = self.env['project.task']
        result_tasks = Task
        for decision in self.sorted('id'):
            # Serialize retries for the same decision, including concurrent calls.
            decision._lock_for_task_result()
            decision._check_is_latest_version()
            task = decision._get_existing_task()
            if task:
                if decision.trang_thai not in ('cho_chuyen', 'da_giao'):
                    raise UserError(_('Quyết định chưa đến bước chuyển việc.'))
                # A retry or a result lookup returns the task already committed.
                decision._workflow_write({
                    'task_id': task.id, 'trang_thai': 'da_giao',
                })
                result_tasks |= task
                continue
            if decision.trang_thai != 'cho_chuyen':
                raise UserError(_('Chỉ quyết định đã duyệt mới được chuyển việc.'))
            if decision.phien_ban_id.trang_thai != 'da_duyet':
                raise UserError(_('Phiên bản văn bản chưa được duyệt.'))
            employee = decision._get_unit_head()
            if decision.nguoi_nhan_id and decision.nguoi_nhan_id != employee:
                raise UserError(_('Người nhận phải là trưởng đơn vị đã chọn.'))

            ma_viec = decision.ma_qd
            if ma_viec[:2].upper() == 'QD':
                ma_viec = 'CV' + ma_viec[2:]
            else:
                ma_viec = 'CV' + ma_viec

            values = {
                'name': decision.cong_viec,
                'description': decision.cau_nguon or '',
                'user_ids': [(6, 0, [employee.user_id.id])],
                'ma_viec': ma_viec,
                'quyet_dinh_id': decision.id,
            }
            if decision.han:
                values['date_deadline'] = fields.Datetime.to_datetime(decision.han)
            task = Task.sudo().create(values)
            update = {'nguoi_nhan_id': employee.id, 'task_id': task.id}
            if not decision.sim_mat_phan_hoi:
                update['trang_thai'] = 'da_giao'
            decision._workflow_write(update)
            result_tasks |= task
            if decision.sim_mat_phan_hoi:
                # The task and link are committed, while the simulated caller
                # receives no task result and sees the decision still pending.
                return True
        if len(result_tasks) == 1:
            return self._open_task(result_tasks)
        return True

    def action_tra_ket_qua(self):
        self._check_reviewer()
        result_tasks = self.env['project.task']
        for decision in self.sorted('id'):
            decision._lock_for_task_result()
            decision._check_is_latest_version()
            if decision.trang_thai not in ('cho_chuyen', 'da_giao'):
                raise UserError(_('Quyết định chưa đến bước chuyển việc.'))
            task = decision._get_existing_task()
            if not task:
                raise UserError(_('Chưa có nhiệm vụ được lưu cho quyết định này.'))
            decision._workflow_write({
                'task_id': task.id, 'trang_thai': 'da_giao',
            })
            result_tasks |= task
        if len(result_tasks) == 1:
            return self._open_task(result_tasks)
        return True


class ProjectTask(models.Model):
    _inherit = 'project.task'

    quyet_dinh_id = fields.Many2one(
        'phe_duyet.quyet_dinh', string='Quyết định phê duyệt',
        ondelete='restrict', copy=False, index=True,
    )
    ma_viec = fields.Char(string='Mã việc', copy=False, index=True)

    _quyet_dinh_unique = models.Constraint(
        'UNIQUE(quyet_dinh_id)', 'Mỗi quyết định chỉ được tạo một nhiệm vụ.'
    )
