from odoo import fields, models, api

class RejectRequest(models.TransientModel):
    _name = 'reject.request'

    request_id = fields.Many2one('purchase.request', string='Request', required=True)
    reason = fields.Text(required=True)

    def action_confirm(self):
        for rec in self:
            rec.request_id.write({'state': 'rejected', 'reject_reason': rec.reason})