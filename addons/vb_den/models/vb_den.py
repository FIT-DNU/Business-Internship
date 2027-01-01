from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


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
    quyet_dinh_ids = fields.One2many("vb.quyet.dinh", "version_id")
    so_ban = fields.Integer(required=True, default=1)
    tep = fields.Binary(attachment=True)
    tep_ten = fields.Char()
    noi_dung = fields.Text()
    state = fields.Selection(
        [("nhap", "Nháp"), ("cho_duyet", "Chờ duyệt"),
         ("da_duyet", "Đã duyệt"), ("tra_lai", "Trả lại")],
        default="nhap", required=True, copy=False,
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

    @api.model_create_multi
    def create(self, vals_list):
        if "default_state" in self.env.context or any(
            "state" in vals for vals in vals_list
        ):
            raise UserError(_("Không được tự đặt trạng thái phiên bản khi tạo."))
        return super().create(vals_list)

    def write(self, vals):
        if "state" in vals:
            raise UserError(_("Chỉ thao tác phê duyệt được đổi trạng thái phiên bản."))
        return super().write(vals)

    def _workflow_write(self, vals):
        return super(VbDenVersion, self).write(vals)

    def _check_group(self, *groups):
        if not any(self.env.user.has_group(group) for group in groups):
            raise UserError(_("Bạn không có quyền thực hiện thao tác này."))

    def _check_latest_version(self):
        for version in self:
            newer = self.env["vb.den.version"].search_count([
                ("van_ban_id", "=", version.van_ban_id.id),
                ("so_ban", ">", version.so_ban),
            ])
            if newer:
                raise UserError(_(
                    "Không thể xử lý phiên bản cũ khi văn bản đã có phiên bản mới."
                ))

    def _lock_for_approval(self):
        self.ensure_one()
        self.flush_recordset(["state"])
        self.env.cr.execute(
            'SELECT id FROM vb_den_version WHERE id = %s FOR UPDATE', [self.id]
        )
        self.invalidate_recordset(["state"])

    def action_trinh_duyet(self):
        self._check_group(
            "vb_den.group_vb_van_thu", "vb_den.group_vb_nguoi_duyet"
        )
        self._check_latest_version()
        for version in self:
            if version.state not in ("nhap", "tra_lai"):
                raise UserError(_("Chỉ phiên bản nháp hoặc đã trả lại mới được trình."))
            version._workflow_write({"state": "cho_duyet", "ly_do_tra": False})
        return True

    def action_tra_lai(self):
        self._check_group("vb_den.group_vb_nguoi_duyet")
        for version in self:
            if not version.ly_do_tra or not version.ly_do_tra.strip():
                raise ValidationError(_("Cần nhập lý do trả lại."))
            version._check_latest_version()
            if version.state != "cho_duyet":
                raise UserError(_("Chỉ phiên bản đang chờ duyệt mới được trả lại."))
            version._workflow_write({"state": "tra_lai"})
        return True

    def action_duyet(self):
        self._check_group("vb_den.group_vb_nguoi_duyet")
        Decision = self.env["vb.quyet.dinh"]
        for version in self.sorted("id"):
            version._lock_for_approval()
            version._check_latest_version()
            if version.state != "cho_duyet":
                raise UserError(_("Chỉ phiên bản mới nhất đang chờ duyệt mới được duyệt."))
            department = version.don_vi_id.sudo()
            manager = department.manager_id
            if not manager or not manager.user_id:
                raise UserError(_(
                    "Đơn vị chưa có trưởng đơn vị kèm tài khoản Odoo."
                ))
            # The decision is created only after approval, using a deterministic
            # code tied to this immutable version.
            Decision.create({
                "ma": "QD%s" % version.id,
                "version_id": version.id,
                "nguoi_phu_trach_id": manager.user_id.id,
            })
            version._workflow_write({
                "state": "da_duyet",
                "nguoi_duyet_id": self.env.user.id,
                "ngay_duyet": fields.Datetime.now(),
            })
        return True


class VbQuyetDinh(models.Model):
    _name = "vb.quyet.dinh"
    _description = "Quyết định phê duyệt văn bản đến"

    ma = fields.Char(required=True)
    version_id = fields.Many2one("vb.den.version", required=True)
    task_id = fields.Many2one("project.task")
    nguoi_phu_trach_id = fields.Many2one("res.users")
    sim_mat_phan_hoi = fields.Boolean(
        string="Mô phỏng mất phản hồi",
        help="Lần chuyển đầu lưu task nhưng giữ quyết định ở trạng thái Chờ chuyển.",
    )
    state = fields.Selection(
        [("cho_chuyen", "Chờ chuyển"), ("da_giao", "Đã giao")],
        default="cho_chuyen", required=True,
    )

    _unique_ma = models.Constraint("UNIQUE(ma)", "Mã quyết định đã tồn tại.")
    _unique_version = models.Constraint(
        "UNIQUE(version_id)", "Phiên bản đã có quyết định."
    )

    @api.model_create_multi
    def create(self, vals_list):
        if "default_state" in self.env.context or any(
            "state" in vals for vals in vals_list
        ):
            raise UserError(_("Không được tự đặt trạng thái quyết định khi tạo."))
        return super().create(vals_list)

    def write(self, vals):
        if "state" in vals:
            raise UserError(_("Chỉ thao tác chuyển việc được đổi trạng thái quyết định."))
        if "task_id" in vals:
            raise UserError(_("Chỉ thao tác chuyển việc được cập nhật liên kết task."))
        if "version_id" in vals and any(
            decision.version_id.id != vals["version_id"] for decision in self
        ):
            raise UserError(_("Không thể đổi phiên bản gắn với quyết định đã tạo."))
        return super().write(vals)

    def _workflow_write(self, vals):
        return super(VbQuyetDinh, self).write(vals)

    def _check_reviewer(self):
        if not self.env.user.has_group("vb_den.group_vb_nguoi_duyet"):
            raise UserError(_("Chỉ người duyệt mới được thực hiện thao tác này."))

    def _check_latest_version(self):
        for decision in self:
            decision.version_id._check_latest_version()

    def _lock_for_task_result(self):
        self.ensure_one()
        self.flush_recordset(["task_id", "state"])
        self.env.cr.execute(
            'SELECT id FROM vb_quyet_dinh WHERE id = %s FOR UPDATE', [self.id]
        )
        self.invalidate_recordset(["task_id", "state"])

    def _get_existing_task(self):
        self.ensure_one()
        task = self.env["project.task"].sudo().search(
            [("vb_quyet_dinh_id", "=", self.id)], limit=1
        )
        if task:
            return task
        linked_task = self.task_id.sudo()
        return (
            linked_task
            if linked_task.vb_quyet_dinh_id == self
            else self.env["project.task"]
        )

    def _open_task(self, task):
        return {
            "type": "ir.actions.act_window",
            "name": _("Nhiệm vụ"),
            "res_model": "project.task",
            "view_mode": "form",
            "res_id": task.id,
            "target": "current",
        }

    def action_chuyen_viec(self):
        self._check_reviewer()
        Task = self.env["project.task"]
        result_tasks = Task
        for decision in self.sorted("id"):
            decision._lock_for_task_result()
            decision._check_latest_version()
            task = decision._get_existing_task()
            if task:
                if decision.state not in ("cho_chuyen", "da_giao"):
                    raise UserError(_("Quyết định chưa đến bước chuyển việc."))
                decision._workflow_write({"task_id": task.id, "state": "da_giao"})
                result_tasks |= task
                continue
            version = decision.version_id
            if decision.state != "cho_chuyen" or version.state != "da_duyet":
                raise UserError(_("Chỉ phiên bản đã duyệt mới được chuyển việc."))
            department = version.don_vi_id.sudo()
            manager = department.manager_id
            if not manager or not manager.user_id:
                raise UserError(_(
                    "Đơn vị chưa có trưởng đơn vị kèm tài khoản Odoo."
                ))
            if decision.nguoi_phu_trach_id != manager.user_id:
                raise UserError(_(
                    "Người phụ trách không còn là trưởng đơn vị hiện tại."
                ))

            ma_viec = decision.ma
            if ma_viec[:2].upper() == "QD":
                ma_viec = "CV" + ma_viec[2:]
            else:
                ma_viec = "CV" + ma_viec
            values = {
                "name": version.viec or version.van_ban_id.so_hieu,
                "description": version.ai_cau_nguon or version.noi_dung or "",
                "user_ids": [(6, 0, [manager.user_id.id])],
                "vb_version_id": version.id,
                "vb_quyet_dinh_id": decision.id,
                "vb_ma_quyet_dinh": decision.ma,
                "vb_ma_cong_viec": ma_viec,
            }
            if version.han:
                values["date_deadline"] = fields.Datetime.to_datetime(version.han)
            task = Task.sudo().create(values)
            update = {"task_id": task.id}
            if not decision.sim_mat_phan_hoi:
                update["state"] = "da_giao"
            decision._workflow_write(update)
            result_tasks |= task
            if decision.sim_mat_phan_hoi:
                return True
        if len(result_tasks) == 1:
            return self._open_task(result_tasks)
        return True

    def action_tra_ket_qua(self):
        self._check_reviewer()
        result_tasks = self.env["project.task"]
        for decision in self.sorted("id"):
            decision._lock_for_task_result()
            decision._check_latest_version()
            if decision.state not in ("cho_chuyen", "da_giao"):
                raise UserError(_("Quyết định chưa đến bước chuyển việc."))
            task = decision._get_existing_task()
            if not task:
                raise UserError(_("Chưa có nhiệm vụ được lưu cho quyết định này."))
            decision._workflow_write({"task_id": task.id, "state": "da_giao"})
            result_tasks |= task
        if len(result_tasks) == 1:
            return self._open_task(result_tasks)
        return True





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

