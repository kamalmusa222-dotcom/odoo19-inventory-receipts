from odoo import api, fields, models


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    receipt_responsible_id = fields.Many2one(
        'hr.employee',
        string='Receipt Responsible',
        tracking=True,
        check_company=True,
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    receipt_responsible_phone = fields.Char(
        string='Responsible Mobile',
        compute='_compute_receipt_responsible_phone',
        store=True,
        readonly=False,
    )
    receipt_responsible_status = fields.Selection(
        [('active', 'Active'), ('inactive', 'Inactive')],
        string='Responsible Status',
        compute='_compute_receipt_responsible_status',
    )

    receipt_goods_condition = fields.Selection(
        [
            ('good', 'Good'),
            ('partial_damage', 'Partially Damaged'),
            ('damaged', 'Damaged'),
            ('missing', 'Missing Items'),
        ],
        string='Goods Condition',
        tracking=True,
    )
    receipt_condition_notes = fields.Text(string='Condition Notes')

    @api.depends('receipt_responsible_id')
    def _compute_receipt_responsible_phone(self):
        # Prefilled from the employee, but editable per receipt without touching the employee record.
        for picking in self:
            employee = picking.receipt_responsible_id
            picking.receipt_responsible_phone = employee.mobile_phone or employee.work_phone or False

    @api.depends('receipt_responsible_id', 'receipt_responsible_id.active')
    def _compute_receipt_responsible_status(self):
        for picking in self:
            employee = picking.receipt_responsible_id
            if not employee:
                picking.receipt_responsible_status = False
            else:
                picking.receipt_responsible_status = 'active' if employee.active else 'inactive'
