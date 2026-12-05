{
    'name': 'Vendor Claims',
    'summary': 'Claim compensation from vendors for damaged or missing goods on receipts',
    'version': '19.0.1.1.0',
    'category': 'Inventory/Purchase',
    'depends': ['stock_receipt_responsible', 'purchase_stock', 'account', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'security/vendor_claim_security.xml',
        'data/ir_sequence_data.xml',
        'report/vendor_claim_report.xml',
        'data/mail_template_data.xml',
        'views/vendor_claim_views.xml',
        'views/stock_picking_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'vendor_claim/static/src/scss/vendor_claim.scss',
        ],
    },
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
}
