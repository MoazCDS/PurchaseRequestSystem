from odoo import models, fields, api

class PurchaseRequest(models.Model):
    _name = "purchase.request"
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = "Purchase Request"

    name = fields.Char(readonly=True, default="New")
    request_date = fields.Date(default=fields.Date.today())
    requested_by = fields.Many2one('res.users', default=lambda self: self.env.user)
    priority = fields.Selection([
        ('1', 'Low'),
        ('2', 'Medium'),
        ('3', 'High'),
        ('4', 'Urgent'),
    ], default='2')
    justification = fields.Text()
    state= fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('dept_approved', 'Department Approved'),
        ('purchase_approved', 'Purchase Approved'),
        ('converted', 'Converted'),
        ('rejected', 'Rejected'),
    ], default='draft')
    total_amount = fields.Float(compute='_compute_total_amount', store=True)
    requires_budget_check = fields.Boolean(compute="_compute_requires_budget_check")

    department_id = fields.Many2one('hr.department', required=True)

    line_ids = fields.One2many('purchase.request.line', 'request_id')

    reject_reason = fields.Char(readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        for rec in records:
            if rec.name == 'New':
                rec.name = self.env['ir.sequence'].next_by_code('purchase_request_seq')
        return records

    @api.depends('total_amount', 'department_id.budget_limit')
    def _compute_requires_budget_check(self):
        for rec in self:
            rec.requires_budget_check = False
            if rec.total_amount > rec.department_id.budget_limit:
                rec.requires_budget_check = True

    @api.depends('line_ids.line_total', 'line_ids')
    def _compute_total_amount(self):
        for rec in self:
            rec.total_amount = sum(line.line_total for line in rec.line_ids)

    def action_submit(self):
        for rec in self:
            rec.state = 'submitted'
            # rec.message_post(
            #     body=f"The request {rec.name} has been submitted",
            #     message_type='notification',
            #     subtype_xmlid='mail.mt_comment',
            #     partner_ids=[rec.department_id.manager_id.id],
            #     author_id=False,
            # )

    def action_department_approve(self):
        for rec in self:
            rec.state = 'dept_approved'
            purchase_manager_group = self.env.ref('purchase.group_purchase_manager')
            users = self.env['res.users'].search([('groups_id', 'in', purchase_manager_group.ids)])

            # for user in users:
            #     rec.message_post(
            #         body=f"Purchase request {rec.name} has been approved by the department and is awaiting your approval.",
            #         message_type='notification',
            #         subtype_xmlid='mail.mt_comment',
            #         partner_ids=[user.partner_id.id],
            #         author_id=False,
            #     )

    def action_purchase_approve(self):
        for rec in self:
            rec.state = 'purchase_approved'

    def action_create_po(self):
        for rec in self:
            rec.state = 'converted'
            po = self.env['purchase.order'].create({
                'partner_id': rec.requested_by.id,
            })
            for line in rec.line_ids:
                po_lines_list = []
                po_line = self.env['purchase.order.line'].create({
                    'order_id': po.id,
                    'product_id': line.product_id.id,
                    'name': line.product_id.name,
                    'product_qty': line.quantity,
                    'product_uom': line.uom_id.id,
                    'price_unit': line.estimated_price,
                    'date_planned': fields.Date.today(),
                })
                po_lines_list.append(po_line)
        return po_lines_list

    def action_reject(self):
        action = self.env['ir.actions.actions']._for_xml_id('cds_purchase_request_system.reject_request_wizard_action')
        action['context'] = {'default_request_id': self.id}
        return action