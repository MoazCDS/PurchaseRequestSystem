from odoo import models, fields, api

class PurchaseRequestLine(models.Model):
    _name = "purchase.request.line"
    _description = "Purchase Request"

    product_id = fields.Many2one('product.product', required=True)
    description = fields.Html(related='product_id.product_tmpl_id.description', readonly=False)
    quantity = fields.Integer()
    estimated_price = fields.Float()
    line_total = fields.Float(compute='_compute_line_total', store=True)
    supplier_id = fields.Many2one('res.partner', required=True, string="Suggested Supplier")
    state = fields.Selection(related='request_id.state', readonly=True)

    request_id = fields.Many2one('purchase.request')
    uom_id = fields.Many2one('uom.uom', related='product_id.uom_id', readonly=True)

    @api.constrains('quantity')
    def _check_quantity(self):
        for rec in self:
            if rec.quantity <= 0:
                raise ValueError('Quantity must be greater than 0')

    @api.depends('estimated_price', 'quantity')
    def _compute_line_total(self):
        for rec in self:
            rec.line_total = rec.estimated_price * rec.quantity