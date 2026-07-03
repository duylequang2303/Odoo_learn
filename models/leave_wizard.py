from odoo import models, fields, api

class LearnEmployeeLeaveWizard(models.TransientModel):
    _name = 'learn.employee.leave.wizard'
    _description = 'Employee Leave Wizard'

    employee_id = fields.Many2one('learn.employee', string="Employee", required=True)
    reason = fields.Text(string="Lý do nghỉ việc", required=True)

    def action_confirm_leave(self):
        self.ensure_one()
        self.employee_id.write({
            'employee_state': 'leave',
            'leave_reason': self.reason
        })
        return {'type': 'ir.actions.act_window_close'}
