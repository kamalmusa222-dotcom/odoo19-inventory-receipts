from odoo import api, fields, models


class VendorClaimLine(models.Model):
    _name = 'vendor.claim.line'
    _description = 'Vendor Claim Line'
    _order = 'claim_id, sequence, id'

    sequence = fields.Integer(default=10)
    claim_id = fields.Many2one('vendor.claim', required=True, ondelete='cascade', index=True)
    company_id = fields.Many2one(related='claim_id.company_id', store=True)
    currency_id = fields.Many2one(related='claim_id.currency_id')
    product_id = fields.Many2one('product.product', string='Product', required=True)
    name = fields.Char(string='Description')
    reason = fields.Selection(
        [('damaged', 'Damaged'), ('missing', 'Missing'), ('other', 'Other')],
        string='Reason', required=True, default='damaged')
    quantity = fields.Float(string='Quantity', digits='Product Unit', default=1.0, required=True)
    uom_id = fields.Many2one(
        'uom.uom', string='Unit', compute='_compute_uom_id', store=True, readonly=False)
    price_unit = fields.Float(
        string='Unit Price', digits='Product Price',
        compute='_compute_price_unit', store=True, readonly=False)
    price_subtotal = fields.Monetary(string='Subtotal', compute='_compute_price_subtotal', store=True)

    @api.depends('product_id')
    def _compute_uom_id(self):
        for line in self:
            if not line.uom_id or line.uom_id not in line.product_id.uom_id | line.product_id.uom_ids:
                line.uom_id = line.product_id.uom_id

    @api.depends('product_id', 'uom_id')
    def _compute_price_unit(self):
        for line in self:
            if not line.product_id:
                continue
            purchase_line = line.claim_id.purchase_id.order_line.filtered(
                lambda l: l.product_id == line.product_id)[:1]
            if purchase_line:
                line.price_unit = purchase_line.product_uom_id._compute_price(
                    purchase_line.price_unit_discounted, line.uom_id or line.product_id.uom_id)
            else:
                line.price_unit = line.product_id.uom_id._compute_price(
                    line.product_id.standard_price, line.uom_id or line.product_id.uom_id)

    @api.depends('quantity', 'price_unit')
    def _compute_price_subtotal(self):
        for line in self:
            line.price_subtotal = line.quantity * line.price_unit
