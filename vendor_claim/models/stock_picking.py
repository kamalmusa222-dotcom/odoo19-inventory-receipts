from odoo import _, fields, models
from odoo.exceptions import UserError
from odoo.fields import Command

from .vendor_claim import CLAIM_TYPES


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    vendor_claim_ids = fields.One2many('vendor.claim', 'picking_id', string='Vendor Claims')
    vendor_claim_count = fields.Integer(compute='_compute_vendor_claim_count')

    def _compute_vendor_claim_count(self):
        for picking in self:
            picking.vendor_claim_count = len(picking.vendor_claim_ids)

    def _prepare_vendor_claim_lines(self):
        """One line per receipt move, quantity guessed from the goods condition."""
        self.ensure_one()
        missing = self.receipt_goods_condition == 'missing'
        lines = []
        for move in self.move_ids.filtered(lambda m: m.state != 'cancel'):
            if missing:
                qty = move.product_uom_qty - move.quantity
                if qty <= 0:
                    continue
            else:
                qty = move.quantity or move.product_uom_qty
            lines.append(Command.create({
                'product_id': move.product_id.id,
                'name': move.product_id.display_name,
                'reason': 'missing' if missing else 'damaged',
                'quantity': qty,
                'uom_id': move.product_uom.id,
            }))
        return lines

    def action_create_vendor_claim(self):
        self.ensure_one()
        if self.picking_type_code != 'incoming':
            raise UserError(_('Vendor claims can only be created from receipts.'))
        if not self.partner_id:
            raise UserError(_('Set the vendor (Receive From) on the receipt first.'))
        claim = self.env['vendor.claim'].create({
            'picking_id': self.id,
            'partner_id': self.partner_id.commercial_partner_id.id,
            'company_id': self.company_id.id,
            'claim_type': self.receipt_goods_condition
            if self.receipt_goods_condition in dict(CLAIM_TYPES) else 'damaged',
            'description': self.receipt_condition_notes
            and '<p>%s</p>' % self.receipt_condition_notes.replace('\n', '<br/>')
            or False,
            'line_ids': self._prepare_vendor_claim_lines(),
        })
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'vendor.claim',
            'res_id': claim.id,
            'view_mode': 'form',
            'views': [(False, 'form')],
        }

    def action_view_vendor_claims(self):
        self.ensure_one()
        action = self.env['ir.actions.act_window']._for_xml_id('vendor_claim.action_vendor_claim')
        action['domain'] = [('picking_id', '=', self.id)]
        action['context'] = {'default_picking_id': self.id, 'default_partner_id': self.partner_id.id}
        if self.vendor_claim_count == 1:
            action.update({'res_id': self.vendor_claim_ids.id, 'view_mode': 'form',
                           'views': [(False, 'form')]})
        return action
