from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.fields import Command

CLAIM_TYPES = [
    ('partial_damage', 'Partially Damaged'),
    ('damaged', 'Damaged'),
    ('missing', 'Missing Items'),
]


class VendorClaim(models.Model):
    _name = 'vendor.claim'
    _description = 'Vendor Claim'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'
    _check_company_auto = True

    name = fields.Char(string='Reference', required=True, copy=False, readonly=True, default='New')
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('sent', 'Sent to Vendor'),
            ('accepted', 'Accepted'),
            ('rejected', 'Rejected'),
            ('compensated', 'Compensated'),
            ('cancel', 'Cancelled'),
        ],
        string='Status', default='draft', required=True, copy=False, tracking=True,
    )
    company_id = fields.Many2one(
        'res.company', required=True, default=lambda self: self.env.company)
    partner_id = fields.Many2one(
        'res.partner', string='Vendor', required=True, tracking=True, check_company=True)
    picking_id = fields.Many2one(
        'stock.picking', string='Receipt', check_company=True, tracking=True,
        domain="[('picking_type_code', '=', 'incoming')]")
    purchase_id = fields.Many2one(
        'purchase.order', string='Purchase Order', check_company=True,
        compute='_compute_purchase_id', store=True, readonly=False, precompute=True)
    claim_type = fields.Selection(CLAIM_TYPES, string='Claim Type', required=True, tracking=True)
    date = fields.Date(default=fields.Date.context_today, required=True)
    user_id = fields.Many2one(
        'res.users', string='Responsible', default=lambda self: self.env.user, tracking=True)
    receipt_responsible_id = fields.Many2one(
        related='picking_id.receipt_responsible_id', string='Receipt Responsible')
    description = fields.Html(string='Description')
    vendor_response = fields.Text(string='Vendor Response')
    currency_id = fields.Many2one(
        'res.currency', required=True,
        compute='_compute_currency_id', store=True, readonly=False, precompute=True)
    line_ids = fields.One2many('vendor.claim.line', 'claim_id', string='Claimed Products', copy=True)
    amount_total = fields.Monetary(
        string='Claimed Amount', compute='_compute_amount_total', store=True, tracking=True)
    credit_note_id = fields.Many2one('account.move', string='Credit Note', copy=False, readonly=True)

    @api.depends('picking_id')
    def _compute_purchase_id(self):
        for claim in self:
            if claim.picking_id.purchase_id:
                claim.purchase_id = claim.picking_id.purchase_id

    @api.depends('purchase_id', 'company_id')
    def _compute_currency_id(self):
        for claim in self:
            claim.currency_id = claim.purchase_id.currency_id or claim.company_id.currency_id

    @api.depends('line_ids.price_subtotal')
    def _compute_amount_total(self):
        for claim in self:
            claim.amount_total = sum(claim.line_ids.mapped('price_subtotal'))

    @api.onchange('picking_id')
    def _onchange_picking_id(self):
        if self.picking_id:
            self.partner_id = self.picking_id.partner_id.commercial_partner_id or self.partner_id
            if self.picking_id.receipt_goods_condition in dict(CLAIM_TYPES):
                self.claim_type = self.picking_id.receipt_goods_condition

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('vendor.claim') or 'New'
        return super().create(vals_list)

    def unlink(self):
        if any(claim.state not in ('draft', 'cancel') for claim in self):
            raise UserError(_('You can only delete draft or cancelled claims.'))
        return super().unlink()

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def _check_has_lines(self):
        for claim in self:
            if not claim.line_ids:
                raise UserError(_('Add at least one claimed product to %s.', claim.name))

    def action_send(self):
        """Open the email composer with the claim letter attached."""
        self.ensure_one()
        self._check_has_lines()
        template = self.env.ref('vendor_claim.mail_template_vendor_claim', raise_if_not_found=False)
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'mail.compose.message',
            'view_mode': 'form',
            'views': [(False, 'form')],
            'target': 'new',
            'context': {
                'default_model': 'vendor.claim',
                'default_res_ids': self.ids,
                'default_template_id': template.id if template else False,
                'default_composition_mode': 'comment',
                'force_email': True,
                'mark_claim_as_sent': True,
            },
        }

    def message_post(self, **kwargs):
        if self.env.context.get('mark_claim_as_sent'):
            self.filtered(lambda c: c.state == 'draft').write({'state': 'sent'})
        return super().message_post(**kwargs)

    def action_mark_sent(self):
        self._check_has_lines()
        self.filtered(lambda c: c.state == 'draft').write({'state': 'sent'})

    def action_accept(self):
        self.filtered(lambda c: c.state == 'sent').write({'state': 'accepted'})

    def action_reject(self):
        self.filtered(lambda c: c.state == 'sent').write({'state': 'rejected'})

    def action_mark_compensated(self):
        """Compensated outside accounting (replacement goods, cash...)."""
        self.filtered(lambda c: c.state == 'accepted').write({'state': 'compensated'})

    def action_cancel(self):
        if any(c.state == 'compensated' for c in self):
            raise UserError(_('A compensated claim cannot be cancelled.'))
        self.write({'state': 'cancel'})

    def action_draft(self):
        self.filtered(lambda c: c.state in ('cancel', 'rejected')).write({'state': 'draft'})

    def action_create_credit_note(self):
        self.ensure_one()
        if self.state != 'accepted':
            raise UserError(_('Only accepted claims can be turned into a credit note.'))
        self._check_has_lines()
        move = self.env['account.move'].create({
            'move_type': 'in_refund',
            'partner_id': self.partner_id.id,
            'company_id': self.company_id.id,
            'currency_id': self.currency_id.id,
            'invoice_origin': self.name,
            'ref': _('Vendor claim %s', self.name),
            'invoice_line_ids': [
                Command.create({
                    'product_id': line.product_id.id,
                    'name': line.name or line.product_id.display_name,
                    'quantity': line.quantity,
                    'product_uom_id': line.uom_id.id,
                    'price_unit': line.price_unit,
                })
                for line in self.line_ids
            ],
        })
        self.write({'credit_note_id': move.id, 'state': 'compensated'})
        self.message_post(body=_('Credit note %s created.', move._get_html_link()))
        return self.action_view_credit_note()

    def action_view_credit_note(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'res_id': self.credit_note_id.id,
            'view_mode': 'form',
            'views': [(False, 'form')],
        }

    def action_view_picking(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'stock.picking',
            'res_id': self.picking_id.id,
            'view_mode': 'form',
            'views': [(False, 'form')],
        }
