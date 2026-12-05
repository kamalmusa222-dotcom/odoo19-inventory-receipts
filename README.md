# Odoo 19 – Inventory Receipts Add-ons

Two Odoo 19 modules that improve the **Receipts** operation of the Inventory app.

| Module | What it does |
|---|---|
| `stock_receipt_responsible` | Adds the **Receipt Responsible** employee (with mobile and active/inactive status) and the **Goods Condition** (Good / Partially Damaged / Damaged / Missing Items, colour coded) with notes on receipts. |
| `vendor_claim` | **Vendor Claims**: create a claim from a receipt with damaged or missing goods, email the claim letter (PDF) to the vendor, track the answer and compensate with a vendor credit note or a replacement. |

`vendor_claim` depends on `stock_receipt_responsible`.

## Requirements

- Odoo 19
- Apps: Inventory, Purchase, Employees (`hr`), Invoicing/Accounting

## Installation

1. Copy both folders into your custom addons path (e.g. `/opt/odoo/custom_addons`).
2. Restart Odoo, then *Apps → Update Apps List*.
3. Install **Vendor Claims** (it installs **Receipt Responsible** automatically).

## Usage

1. Open a receipt, pick the receipt responsible and the goods condition.
2. If the goods are damaged or missing, click **Create Vendor Claim**: vendor, purchase order, products, quantities and prices are filled from the receipt.
3. **Send by Email** → **Vendor Accepted / Rejected** → **Create Credit Note** (or mark as compensated).

Claims are under *Inventory → Operations → Vendor Claims* and *Purchase → Orders → Vendor Claims*.

Arabic translations are included.

---

## بالعربية

موديولان لأودو 19 لتحسين عملية **الاستلام** في تطبيق المخزون:

- **مسؤول الاستلام** (`stock_receipt_responsible`): يضيف موظف الاستلام مع رقم جواله وحالته (نشط / غير نشط)، وحالة البضاعة (سليمة / تالفة جزئياً / تالفة / ناقصة) بالألوان مع ملاحظات.
- **مطالبات الموردين** (`vendor_claim`): إنشاء مطالبة للمورد من الاستلام عند وجود تلف أو نقص، وإرسال خطاب المطالبة بالبريد، ومتابعة رد المورد، ثم التعويض بإشعار دائن أو استبدال.

التثبيت: انسخ المجلدين إلى مسار الـ custom addons، ثم أعد تشغيل أودو وحدّث قائمة التطبيقات وثبّت **Vendor Claims**.

## License

LGPL-3
