from odoo import models, fields, api

class LearnJob(models.Model):
    _name = 'learn.job'
    _description = 'Job position manager'

    name = fields.Char(string='Job Title', required=True)
    code = fields.Char(string='Job Code', readonly=True, copy=False)
    description = fields.Text(string='Description')
    employee_ids = fields.Many2many(
        comodel_name='learn.employee',
        relation='employee_job_rel',
        column1='job_id',
        column2='employee_id',
        string='Employees'
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('code'):
                vals['code'] = self.env['ir.sequence'].next_by_code('learn.job.seq') or 'New'
        return super(LearnJob, self).create(vals_list)
