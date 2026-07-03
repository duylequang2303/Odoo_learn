from odoo import models, fields, api
from odoo.exceptions import ValidationError
from dateutil.relativedelta import relativedelta
from datetime import date
import re

class Employee(models.Model):
    _name = 'learn.employee'
    _description = 'Employee information manager'

    name = fields.Char(string="Họ và tên", required=True)
    employee_code = fields.Char(string="Mã nhân viên", readonly=True, copy=False)
    dob = fields.Date(string="Date of Birth")
    phone = fields.Char(string="Phone", required=True)
    address = fields.Text(string="Address")
    email = fields.Char(string="Email")
    company = fields.Char(string="Company", default="Công ty TNHH", readonly=True)
    gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other')
    ], string="Gender")
    department_id = fields.Many2one('learn.department', string="Department")
    department_description = fields.Text(related='department_id.description', string="Department Description", readonly=True)
    job_ids = fields.Many2many(
        comodel_name='learn.job',
        relation='employee_job_rel',
        column1='employee_id',
        column2='job_id',
        string="Job Positions"
    )
    image_1920 = fields.Image(string="Image")
    age = fields.Integer(string="Age", compute='_compute_age', store=True)

    @api.depends('dob')
    def _compute_age(self):
        today = date.today()
        for record in self:
            if record.dob:
                record.age = relativedelta(today, record.dob).years
            else:
                record.age = 0

    @api.constrains('dob')
    def _check_dob(self):
        today = date.today()
        for record in self:
            if record.dob:
                if record.dob > today:
                    raise ValidationError(
                        "⚠️ Ngày sinh không hợp lệ! Ngày sinh không thể ở tương lai."
                    )
                age = relativedelta(today, record.dob).years
                if age > 100:
                    raise ValidationError(
                        f"⚠️ Ngày sinh không hợp lệ! Tuổi tính được là {age}, vượt quá 100 tuổi."
                    )
                if age < 16:
                    raise ValidationError(
                        f"⚠️ Nhân viên chưa đủ tuổi lao động! Tuổi hiện tại: {age} tuổi (tối thiểu 16 tuổi)."
                    )

    @api.constrains('phone')
    def _check_phone(self):
        for record in self:
            if record.phone:
                # Cho phép số, dấu +, dấu cách, dấu gạch ngang
                cleaned = re.sub(r'[\s\-\+]', '', record.phone)
                if not cleaned.isdigit():
                    raise ValidationError(
                        "⚠️ Số điện thoại không hợp lệ! Chỉ được nhập số (0-9), không nhập chữ."
                    )
                if len(cleaned) < 9 or len(cleaned) > 12:
                    raise ValidationError(
                        f"⚠️ Số điện thoại không hợp lệ! Độ dài phải từ 9-12 chữ số (hiện tại: {len(cleaned)} số)."
                    )

    @api.constrains('email')
    def _check_email(self):
        for record in self:
            if record.email:
                pattern = r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$'
                if not re.match(pattern, record.email):
                    raise ValidationError(
                        f"⚠️ Email không hợp lệ! '{record.email}' không đúng định dạng (VD: example@gmail.com)."
                    )
    
    # 1. Thêm trường lưu trạng thái task
    state = fields.Selection([
        ('todo', 'TODO'),
        ('doing', 'DOING'),
        ('analyst', 'ANALYST'),
        ('development', 'DEVELOPMENT'),
        ('testing', 'TESTING'),
        ('reopen', 'REOPEN'),
        ('done', 'DONE'),
        ('release', 'RELEASE')
    ], string='Trạng thái Task', default='todo', tracking=True)

    # Trạng thái nhân sự
    employee_state = fields.Selection([
        ('onboard', 'Onboard'),
        ('active', 'Đang làm việc'),
        ('leave', 'Nghỉ việc')
    ], string='Trạng thái nhân sự', default='onboard', tracking=True)
    leave_reason = fields.Text(string="Lý do nghỉ việc", readonly=True)

    def to_active(self):
        for record in self:
            record.employee_state = 'active'

    def to_leave(self):
        for record in self:
            record.employee_state = 'leave'

    def to_onboard(self):
        for record in self:
            record.employee_state = 'onboard'

    def action_open_leave_wizard(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Xác nhận lý do nghỉ việc',
            'res_model': 'learn.employee.leave.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_employee_id': self.id},
        }

    # 2. Hàm xử lý logic khi bấm nút "CHUYỂN TASK" sang QC
    def action_chuyen_task(self):
        for record in self:
            # Tự động đổi tên thành QC - {Tên task} giống file hướng dẫn
            if not record.name.startswith('QC - '):
                record.name = f"QC - {record.name}"
            # Ép trạng thái về DONE nếu dev quên chưa chuyển
            record.state = 'done'

    # 3. Override create để tự động sinh mã nhân viên (Odoo 18 chuẩn batch)
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            # Tự động viết hoa chữ cái đầu mỗi từ trong tên
            if vals.get('name'):
                vals['name'] = vals['name'].title()
            # Sinh mã nhân viên tự động bằng Odoo Sequence
            if not vals.get('employee_code'):
                vals['employee_code'] = self.env['ir.sequence'].next_by_code('learn.employee.seq') or 'New'
        return super().create(vals_list)

    # 4. Override write để xử lý logic khi cập nhật dữ liệu
    def write(self, vals):
        # Tự động viết hoa chữ cái đầu mỗi từ trong tên nhân viên
        if 'name' in vals and vals['name']:
            vals['name'] = vals['name'].title()

        # Không cho phép thay đổi mã nhân viên sau khi đã tạo
        if 'employee_code' in vals:
            raise ValidationError(
                "⚠️ Không được phép thay đổi mã nhân viên sau khi đã tạo!"
            )

        # Không cho phép thay đổi lý do nghỉ việc sau khi đã xác nhận
        if 'leave_reason' in vals:
            for record in self:
                if record.leave_reason and record.leave_reason != vals['leave_reason']:
                    raise ValidationError(
                        "⚠️ Không được phép thay đổi lý do nghỉ việc sau khi đã xác nhận!"
                    )

        return super().write(vals)

    # 5. Override unlink để kiểm soát việc xóa nhân viên
    def unlink(self):
        for employee in self:
            if employee.employee_state != 'leave' and employee.department_id and employee.phone:
                raise ValidationError(
                    f"⚠️ Không thể xóa nhân viên '{employee.name}'! "
                    f"Nhân viên đang làm việc và đã được gán phòng ban & số điện thoại. "
                    f"Vui lòng chuyển trạng thái nhân sự sang 'Nghỉ việc' trước."
                )
        return super(Employee, self).unlink()

    # 6. Hàm xóa nhân viên từ nút bấm trên form view
    def action_delete_employee(self):
        self.unlink()
        # Sau khi xóa → redirect về danh sách nhân viên
        return {
            'type': 'ir.actions.act_window',
            'name': 'Employees',
            'res_model': 'learn.employee',
            'view_mode': 'list,form',
            'target': 'current',
        }

    # 7. Override copy để xóa các trường duy nhất khi duplicate
    def copy(self, default=None):
        if default is None:
            default = {}
        # Thêm prefix "Copy of" vào tên để tránh trùng
        default['name'] = f"Copy of {self.name}"
        # Xóa mã nhân viên → create() sẽ tự sinh mã mới
        default['employee_code'] = False
        # Xóa email (không bắt buộc) → người dùng nhập lại
        default['email'] = False
        # Lưu ý: phone là required=True nên KHÔNG thể xóa,
        # người dùng cần tự sửa số điện thoại sau khi duplicate
        return super(Employee, self).copy(default)
