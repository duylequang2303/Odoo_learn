from odoo import models, fields, api

class LearnDepartment(models.Model):
    _name = 'learn.department'
    _description = 'Department information manager'

    name = fields.Char(string='Department Name', required=True)
    code = fields.Char(string='Department Code')
    description = fields.Text(string='Description')
    employee_ids = fields.One2many(
        comodel_name='learn.employee', inverse_name='department_id', string='Employee'
    )
    employee_count = fields.Integer(
        string='Employee Count', compute='_compute_employee_count', store=True
    )

    @api.depends('employee_ids')
    def _compute_employee_count(self):
        for record in self:
            record.employee_count = len(record.employee_ids)

    def generate_employee(self):
        self.ensure_one()
        emp_vals = {
            'name': 'Auto',
            'phone': '099879798',
            'department_id': self.id,
        }
        self.env['learn.employee'].create(emp_vals)
        return True

    def action_view_employees(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Nhân viên',
            'res_model': 'learn.employee',
            'view_mode': 'list,form',
            'domain': [('department_id', '=', self.id)],
            'context': {'default_department_id': self.id},
            'target': 'current',
        }


