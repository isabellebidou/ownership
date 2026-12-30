# Invoicing

Invoices, bills, journal entries, taxes, payments, reconciliation, invoice PDFs and the link from sale orders. Odoo's modules here stay unchanged: extend them from your own addon under `addons/`.

## Modules

- `account` (app name "Invoicing"): the whole accounting core. Depends on `base_setup`, `onboarding`, `product`, `analytic`, `portal`, `digest`: `addons/account/__manifest__.py`.
- `account_payment`: online payment of invoices on the portal and payments created from transactions. Depends on `account` and `payment`, and auto-installs with `account`: `addons/account_payment/__manifest__.py`.
- `sale`: creates invoices from orders and links their lines: `addons/sale/models/sale_order.py`, `addons/sale/models/account_move_line.py`.

## Main models

| Model | Key fields and notes | Where |
|---|---|---|
| `account.move` | Every invoice, bill and entry. `state` is draft, posted or cancel. `move_type` is entry, out_invoice, out_refund, in_invoice, in_refund, out_receipt or in_receipt | `addons/account/models/account_move.py:80`, `addons/account/models/account_move.py:138` |
| `account.move` lines | `line_ids` holds all journal items. `invoice_line_ids` is a subset of them | `addons/account/models/account_move.py:194`, `addons/account/models/account_move.py:374` |
| `account.move` payment | `payment_state` is stored and computed from reconciliation. `status_in_payment` adds draft, posted, sent and cancel for display | `addons/account/models/account_move.py:618` |
| `account.move.line` | `display_type` (product, tax, payment_term, cogs, epd, rounding, line_section, line_note and more), `balance`, `amount_currency`, `tax_ids`, `amount_residual` | `addons/account/models/account_move_line.py:22`, `addons/account/models/account_move_line.py:386` |
| `account.journal` | `type` is sale, purchase, cash, bank, credit or general | `addons/account/models/account_journal.py:94` |
| `account.account` | Shared between companies through `company_ids`. `code` is computed from the company-dependent `code_store` | `addons/account/models/account_account.py:46`, `addons/account/models/account_account.py:121` |
| `account.tax` | `amount_type` (group, fixed, percent, division), `type_tax_use`, repartition lines | `addons/account/models/account_tax.py:54` |
| `account.payment` | `state` is draft, paid, reconciled, canceled or rejected. `move_id` is optional | `addons/account/models/account_payment.py:8`, `addons/account/models/account_payment.py:37` |
| `account.partial.reconcile`, `account.full.reconcile` | A partial matches one debit line with one credit line. A full reconcile groups a fully matched set | `addons/account/models/account_partial_reconcile.py:12`, `addons/account/models/account_full_reconcile.py:7` |
| `account.invoice.report` | Read-only SQL view over invoice lines for analysis. Columns come from `_select_list` | `addons/account/report/account_invoice_report.py:9`, `addons/account/report/account_invoice_report.py:94` |

## Flows

### Create and sync

- `create` refuses `state='posted'`. It wraps the ORM call in `_check_balanced` and `_sync_dynamic_lines`: `addons/account/models/account_move.py:3995`.
- The sync stack builds and updates payment term, tax, discount, rounding and early-payment lines, so set invoice lines and let it do the rest: `addons/account/models/account_move.py:3801`.
- An unbalanced entry raises `UserError`: `addons/account/models/account_move.py:2945`.

### Post, reset, cancel, reverse

- `action_post` (button) calls `_post(soft=False)`. Put posting logic in an override of `_post`, which other flows call directly: `addons/account/models/account_move.py:6881`, `addons/account/models/account_move.py:6181`.
- `_post` requires `account.group_account_invoice` unless superuser. With `soft=True`, the default, future-dated moves are only scheduled for auto-posting: `addons/account/models/account_move.py:6181`.
- `button_draft` accepts posted or cancelled moves and deletes analytic and COGS lines. Hashed entries and exchange-difference entries cannot be reset: `addons/account/models/account_move.py:6980`, `addons/account/models/account_move.py:7101`.
- `button_cancel` resets posted moves to draft, removes reconciliation and sets `state='cancel'`: `addons/account/models/account_move.py:7130`.
- Credit notes and reversals go through `_reverse_moves`: `addons/account/models/account_move.py:5921`.

### Taxes

- All tax math works on "base line" dicts: `_prepare_base_line_for_taxes_computation`, `_add_tax_details_in_base_lines`, `_round_base_lines_tax_details`, then `_get_tax_totals_summary`: `addons/account/models/account_tax.py:1588`, `addons/account/models/account_tax.py:1815`, `addons/account/models/account_tax.py:2221`, `addons/account/models/account_tax.py:2763`.
- A move collects its base and tax lines in `_get_rounded_base_and_tax_lines`; `tax_totals` is computed from them: `addons/account/models/account_move.py:1870`, `addons/account/models/account_move.py:1932`.
- The same engine exists in JavaScript. A change to the computation must be made on both sides: `addons/account/static/src/helpers/account_tax.js`, `addons/account/models/account_tax.py:1815`.

### Payments and reconciliation

- `action_register_payment` needs posted moves and opens the `account.payment.register` wizard: `addons/account/models/account_move.py:6788`, `addons/account/wizard/account_payment_register.py:13`.
- The wizard runs `_create_payments`: `_init_payments`, `_post_payments`, `_reconcile_payments`: `addons/account/wizard/account_payment_register.py:1297`.
- `account.payment.action_post` sets the state to paid: `addons/account/models/account_payment.py:1202`.
- A journal entry is generated only for payments that have an `outstanding_account_id`: `addons/account/models/account_payment.py:1145`.
- Reconcile with `lines.reconcile()` and undo with `remove_move_reconcile()`. Both sit on `account.move.line`: `addons/account/models/account_move_line.py:3509`, `addons/account/models/account_move_line.py:3513`.
- `_compute_payment_state` derives not_paid, partial, in_payment, paid or reversed. Invoicing alone reports "paid" where the `_get_invoice_in_payment_state` hook would give "in_payment": `addons/account/models/account_move.py:1284`, `addons/account/models/account_move.py:8257`.

### Online payment (account_payment)

- When a transaction is done, `_post_process` posts draft invoices, then `_create_payment` creates, posts and reconciles the payment: `addons/account_payment/models/payment_transaction.py:120`, `addons/account_payment/models/payment_transaction.py:177`.
- Posting a payment that has a saved token and no transaction creates one and charges it: `addons/account_payment/models/account_payment.py:132`.
- Portal routes include `/invoice/transaction/<int:invoice_id>` and `/my/invoices/overdue`: `addons/account_payment/controllers/payment.py`, `addons/account_payment/controllers/portal.py`.

### From sale orders

- `sale.order._create_invoices` calls `_prepare_invoice` for the header and `_get_invoiceable_lines` for the lines, groups them, then `_create_account_invoices`: `addons/sale/models/sale_order.py:2035`, `addons/sale/models/sale_order.py:1840`, `addons/sale/models/sale_order.py:1967`.
- Each line's values come from `_prepare_invoice_lines_vals_list`, which wraps `_prepare_invoice_line`: `addons/sale/models/sale_order_line.py:2067`.
- The link is many2many: `sale.order.line.invoice_lines` and `account.move.line.sale_line_ids` share one relation table: `addons/sale/models/sale_order_line.py:330`, `addons/sale/models/account_move_line.py:12`.
- Down payments go through the advance wizard: `addons/sale/wizard/sale_make_invoice_advance.py:166`.

### Send and print

- Send opens `account.move.send.wizard` (one move) or `account.move.send.batch.wizard`; shared logic is in the abstract `account.move.send`: `addons/account/models/account_move.py:6810`, `addons/account/models/account_move_send.py:14`.
- Hooks around PDF generation are `_hook_invoice_document_before_pdf_report_render` and `_hook_invoice_document_after_pdf_report_render`: `addons/account/models/account_move_send.py:409`.

## Views, reports and assets

| XML id | What | Where |
|---|---|---|
| `account.view_move_form` | Form for all move types | `addons/account/views/account_move_views.xml:776` |
| `account.view_invoice_tree`, `account.view_out_invoice_tree` | Invoice lists; the second is a primary child of the first | `addons/account/views/account_move_views.xml:569` |
| `account.view_account_invoice_filter` | Invoice search view | `addons/account/views/account_move_views.xml:1825` |
| `account.view_account_payment_form` | Payment form | `addons/account/views/account_payment_view.xml:137` |
| `account.view_account_journal_form` | Journal form | `addons/account/views/account_journal_views.xml:25` |
| `account.view_tax_form` | Tax form | `addons/account/views/account_tax_views.xml:190` |
| `account.view_account_payment_register_form` | Register payment wizard | `addons/account/wizard/account_payment_register_views.xml:5` |
| `account.account_invoices` | PDF with payments, report `account.report_invoice_with_payments` | `addons/account/views/account_report.xml:5` |
| `account.account_invoices_without_payment` | PDF without payments, report `account.report_invoice` | `addons/account/views/account_report.xml:30` |
| `account.report_invoice_document` | QWeb body of the invoice | `addons/account/views/report_invoice.xml:4` |

- Backend assets are under `addons/account/static/src`. The tax totals widget is `account-tax-totals-field` and the payments widget is `payment`: `addons/account/static/src/components/tax_totals/tax_totals.js`, `addons/account/static/src/components/account_payment_field/account_payment_field.js`.
- PDF styles go in the `web.report_assets_common` and `web.report_assets_pdf` bundles: `addons/account/__manifest__.py`.

## How to extend from a custom addon

Depend on `account` (and `sale` if you touch order invoicing), then use these anchors. The dependency goes in your own manifest, modelled on `addons/account_payment/__manifest__.py`.

- Move form, stat buttons: `//div[@name='button_box']`. Payment buttons: `//button[@id='account_invoice_payment_btn']`, as `account_payment` does in `addons/account_payment/views/account_move_views.xml:4`.
- Move form, header fields: `//group[@id='header_left_group']` and `//group[@id='header_right_group']`: `addons/account/views/account_move_views.xml:1128`.
- Move form, tabs: `//page[@id='invoice_tab']`, `//page[@name='aml_tab']`. Two pages are named `other_info`, so target them by `@id='other_tab'` or `@id='other_tab_entry'`, not by name: `addons/account/views/account_move_views.xml:1660`.
- Buttons such as `action_post` appear twice with different conditions, so an xpath on `@name` alone hits only the first: `addons/account/views/account_move_views.xml:783`.
- Line columns: xpath inside `//field[@name='invoice_line_ids']` and target the list, not only the field: `addons/account/views/account_move_views.xml:1289`.
- Invoice PDF: inherit `account.report_invoice_document`. Useful anchors are `//table[@name='invoice_line_table']`, `th[@name='th_description']`, `td[@name='account_invoice_line_name']`, `div[@id='total']`, `div[@id='payment_term']` and `div[@name='comment']`: `addons/account/views/report_invoice.xml:159`.
- A different invoice layout: override `_get_name_invoice_report`: `addons/account/models/account_move.py:8263`.
- Extra invoice header values from a sale order: override `_prepare_invoice` and call super. Per line: override `_prepare_invoice_line`: `addons/sale/models/sale_order.py:1840`, `addons/sale/models/sale_order_line.py:2070`.
- Extra column in invoice analysis: add the field and extend `_select_list`: `addons/account/report/account_invoice_report.py:94`.

## Access rights

- Groups are `account.group_account_readonly`, `group_account_invoice`, `group_account_basic`, `group_account_user` and `group_account_manager`. The comment at the top explains how they stack: `addons/account/security/account_security.xml`.
- Access is defined in the `ir.access` CSV files (columns: id, name, model, group, operation as a subset of "crud", domain): `addons/account/security/ir.access.csv`, `addons/account_payment/security/ir.access.csv`.
- A row with a group grants access; a row without a group restricts everyone (multi-company rules): `odoo/addons/base/models/ir_access.py:66`.
- Portal users read only their own non-draft, non-cancelled invoices: `addons/account/security/ir.access.csv:36`.
- General rules: `.claude/skills/odoo-security/SKILL.md`, `.claude/skills/odoo-guidelines/SKILL.md`.

## Tests

- Base classes are `AccountTestInvoicingCommon` and `AccountTestInvoicingWithBanksCommon`. Build data with `_create_invoice` or `_create_invoice_one_line`; `init_invoice` is deprecated: `addons/account/tests/common.py:44`, `addons/account/tests/common.py:574`.
- Good starting points: `addons/account/tests/test_account_move_out_invoice.py`, `addons/account/tests/test_account_move_reconcile.py`, `addons/account/tests/test_account_payment.py`, `addons/account/tests/test_taxes_computation.py`, `addons/account_payment/tests/test_payment_flows.py`, `addons/sale/tests/test_sale_to_invoice.py`.
- Tag your tests `@tagged('post_install', '-at_install')`, as these do: `addons/account/tests/test_account_payment.py:12`.

Run one class or one module with `--test-tags` (defined in `odoo/tools/config.py:324`), on a database kept for tests. `-u` only updates installed modules, so install your addon with `-i` the first time:

```
uv run python odoo-bin -c odoo.conf -d <test_db> -i account --test-tags /account:TestAccountPayment --http-port 8070 --stop-after-init
uv run python odoo-bin -c odoo.conf -d <test_db> -i my_addon --test-tags /my_addon --http-port 8070 --stop-after-init
```

## Pitfalls and differences from older Odoo

- Access rights are `ir.access` rows. Do not write the old model-access CSV or `ir.rule` records: `addons/account/security/ir.access.csv`.
- A payment is not a journal entry: it may have no `move_id`, and its states are not draft, posted, cancel. Invoices link to payments through `matched_payment_ids` as well as through reconciliation: `addons/account/models/account_payment.py:37`, `addons/account/models/account_move.py:216`.
- A posted invoice can still be "not_paid", "partial" or "paid"; test `payment_state`, not `state`: `addons/account/models/account_move.py:618`.
- `payment_state` can also be "blocked" or "invoicing_legacy", which the compute preserves: `addons/account/models/account_move.py:1284`.
- `document_tax_mode` on the move is passed from the sale order and kept on reversal. Carry it over when you build invoice values yourself: `addons/sale/models/sale_order.py:1840`, `addons/account/models/account_move.py:5921`.
- Product lines have `display_type='product'`, not False. Filter on it: `addons/account/models/account_move.py:1870`.
- `journal_id`, `date` and `display_type` are computed and stored; pass them only to override the default: `addons/account/models/account_move.py:169`, `addons/account/models/account_move_line.py:386`.
- Raw SQL here must flush first, and `ir.access` rules do not apply to it. Follow the existing use of `SQL` and `flush_model`: `addons/account/models/account_move.py:7101`.
- A database needs a chart of accounts before you can invoice. Charts are loaded by `account.chart.template.try_loading`: `addons/account/models/chart_template.py:173`, `addons/account/models/template_generic_coa.py`.
