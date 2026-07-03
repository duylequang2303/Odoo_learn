from odoo import models, fields

class LearnSupplier(models.Model):
    _name = 'learn.supplier'
    _description = 'Supplier information manager'

    name = fields.Char(string='Supplier Name', required=True)
    code = fields.Char(string='Supplier Code')
    phone = fields.Char(string='Phone')
    email = fields.Char(string='Email')
    address = fields.Text(string='Address')
    description = fields.Text(string='Description')
