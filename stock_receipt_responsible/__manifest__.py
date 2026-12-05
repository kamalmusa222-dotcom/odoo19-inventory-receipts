{
    'name': 'Receipt Responsible',
    'summary': 'Add the employee responsible for receiving goods on receipts',
    'version': '19.0.1.3.0',
    'category': 'Inventory/Inventory',
    'depends': ['stock', 'hr'],
    'data': [
        'views/stock_picking_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'stock_receipt_responsible/static/src/scss/goods_condition.scss',
        ],
    },
    'license': 'LGPL-3',
    'installable': True,
}
