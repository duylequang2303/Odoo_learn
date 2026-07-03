from odoo import models, fields


class LearnCustomer(models.Model):
    _name = 'learn.customer'
    _description = 'Customer Information'

    name = fields.Char(string='Customer Name', required=True)
    code = fields.Char(string='Customer Code')
    phone = fields.Char(string='Phone')
    email = fields.Char(string='Email')
    address = fields.Text(string='Address')
    gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other')
    ], string='Gender')
    date_of_birth = fields.Date(string='Date of Birth')
    description = fields.Text(string='Notes')
