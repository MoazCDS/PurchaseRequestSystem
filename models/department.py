import datetime
from odoo import models, fields, api

class Department(models.Model):
    _inherit = "hr.department"

    budget_limit = fields.Float()
    current_month_spent = fields.Float(compute="_compute_current_month_spent", store=True)
    remaining_budget = fields.Float(compute="_compute_remaining_budget", store=True)
    purchase_request_ids = fields.One2many('purchase.request', 'department_id')
    preferred_supplier_ids = fields.Many2many('res.partner',string='Preferred Suppliers',
        domain="[('supplier_rank', '>', 0)]"
    )
    standard_lead_time = fields.Integer()

    @api.depends('purchase_request_ids.total_amount', 'purchase_request_ids', 'purchase_request_ids.department_id')
    def _compute_current_month_spent(self):
        for rec in self:
            rec.current_month_spent = 0
            req_this_month = self.env['purchase.request'].search([
                ('department_id', '=', rec.id),
                ('request_date', '>=', datetime.date.today().replace(day=1)),
                ('request_date', '<=', datetime.date.today().replace(day=31)),
            ])
            rec.current_month_spent = sum(req.total_amount for req in req_this_month)

    @api.depends('budget_limit', 'current_month_spent')
    def _compute_remaining_budget(self):
        for rec in self:
            rec.remaining_budget = rec.budget_limit - rec.current_month_spent

    def action_department_purchase_requests(self):
        self.ensure_one()
        return {
            'name': 'Purchase Requests',
            'type': 'ir.actions.act_window',
            'res_model': 'purchase.request',
            'view_mode': 'list,form',
            'domain': [('department_id', '=', self.id)],
            'context': {'default_department_id': self.id},
            'target': 'current',
        }

    def action_department_budget_analysis(self):
        self.ensure_one()
        return {
            'name': 'Budget Analysis',
            'type': 'ir.actions.act_window',
            'res_model': 'purchase.request',
            'view_mode': 'kanban,graph,pivot',
            'domain': [('department_id', '=', self.id)],
            'context': {
                'default_department_id': self.id,
                'search_default_group_by_state': 1,
                'search_default_this_month': 1,
            },
            'target': 'current',
        }

    def action_department_own_purchase_requests(self):
        self.ensure_one()
        return {
            'name': 'Purchase Requests',
            'type': 'ir.actions.act_window',
            'res_model': 'purchase.request',
            'view_mode': 'list,form',
            'domain': [('department_id', '=', self.id), ('create_uid', '=', self.env.uid)],
            'context': {'default_department_id': self.id},
            'target': 'current',
        }