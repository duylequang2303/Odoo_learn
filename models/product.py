from odoo import models, fields

class LearnProduct(models.Model):
    _name = 'learn.product'
    _description = 'Product information manager'

    name = fields.Char(string='Product Name', required=True)
    code = fields.Char(string='Product Code')
    price = fields.Float(string='Price')
    description = fields.Text(string='Description')
