# Sales

Quotations and sales orders: pricing, confirmation, invoicing, delivery hooks, the customer portal and reports. Odoo's modules stay unchanged; add behavior from your own addon under `addons/`.

## Modules

| Module | Role |
| --- | --- |
| `sales_team` | Sales teams, members, CRM tags and the three sales groups (`addons/sales_team/__manifest__.py`, `addons/sales_team/security/sales_team_security.xml`) |
| `sale` | Orders, lines, pricing, invoicing, portal, payment, reports (`addons/sale/__manifest__.py`) |
| `sale_management` | The "Sales" app: quotation templates and optional lines; turns on the menus of `sale` (`addons/sale_management/__manifest__.py`, `addons/sale_management/__init__.py:16`) |
| `sale_stock` | Delivery orders and delivered quantity from stock moves (`addons/sale_stock/__manifest__.py`) |
| `sale_service`, `sale_project`, `sale_timesheet` | Services, tasks, projects, timesheets (`addons/sale_service/__manifest__.py`, `addons/sale_project/__manifest__.py`, `addons/sale_timesheet/__manifest__.py`) |
| `sale_purchase`, `sale_mrp` | Purchase orders for outsourced services; manufacturing and kits (`addons/sale_purchase/__manifest__.py`, `addons/sale_mrp/__manifest__.py`) |
| `sale_loyalty`, `sale_margin`, `sale_crm` | Rewards, margins, quotations from opportunities (`addons/sale_loyalty/__manifest__.py`, `addons/sale_margin/__manifest__.py`, `addons/sale_crm/__manifest__.py`) |

Every other sale module has one line in `docs/specs/modules.md`.

## Main models

- `sale.order` mixes in portal, chatter, activities, UTM, product catalog and document import (`addons/sale/models/sale_order.py:34`).
- `state` is `draft` (quotation), `sent`, `sale` or `cancel` (`addons/sale/models/sale_order.py:26`). There is no `done`; locking is the separate boolean `locked` (`addons/sale/models/sale_order.py:95`).
- `invoice_status` is `no`, `to invoice`, `invoiced` or `upselling` (`addons/sale/models/sale_order.py:19`, `addons/sale/models/sale_order.py:866`). `invoicing_closed` forces `invoiced` (`addons/sale/models/sale_order.py:98`).
- Order money and terms: `pricelist_id`, `currency_id`, `order_line`, `amount_untaxed`, `amount_total`, `require_signature`, `prepayment_percent`, `validity_date` (`addons/sale/models/sale_order.py:138`, `addons/sale/models/sale_order.py:264`, `addons/sale/models/sale_order.py:339`).
- `delivery_status` in `sale` looks only at `consu` lines (`addons/sale/models/sale_order.py:1015`); `sale_stock` overrides it from pickings (`addons/sale_stock/models/sale_order.py:77`).
- `sale.order.line`: `display_type` marks sections, subsections and notes (`addons/sale/models/sale_order_line.py:74`); taxes are `tax_ids` and the unit is `product_uom_id` (`addons/sale/models/sale_order_line.py:163`, `addons/sale/models/sale_order_line.py:202`).
- Line quantities: `product_uom_qty`, `qty_delivered`, `qty_invoiced`, `qty_to_invoice` (`addons/sale/models/sale_order_line.py:153`, `addons/sale/models/sale_order_line.py:285`, `addons/sale/models/sale_order_line.py:306`).
- Combo items and linked lines use `linked_line_id` and `combo_item_id` (`addons/sale/models/sale_order_line.py:179`, `addons/sale/models/sale_order_line.py:199`).
- Product fields added by `sale`: `invoice_policy` (`order` or `delivery`), `service_type`, `reinvoice_policy`, `optional_product_ids` (`addons/sale/models/product_template.py:15`, `addons/sale/models/res_company.py:9`).
- Company settings cover online signature and payment, quotation validity, default invoice policy, automatic invoicing and the discount product (`addons/sale/models/res_company.py:36`).
- Quotation templates are `sale.order.template` and `sale.order.template.line` (`addons/sale_management/models/sale_order_template.py:9`, `addons/sale_management/models/sale_order_template_line.py:9`).
- Teams are `crm.team` and `crm.team.member` (`addons/sales_team/models/crm_team.py:9`, `addons/sales_team/models/crm_team_member.py:7`); the order's team comes from `_get_default_team_id` (`addons/sales_team/models/crm_team.py:19`).

## Main flows

- Create: the name comes from the `sale.order` sequence (`addons/sale/models/sale_order.py:1457`). Copying drops down payment lines (`addons/sale/models/sale_order.py:1473`).
- Pricing: `_compute_price_unit` skips invoiced lines, down payments, global discounts and manually edited prices (`addons/sale/models/sale_order_line.py:771`). A price is manual when `price_unit` differs from `technical_price_unit`.
- Price chain: `_reset_price_unit`, `_get_display_price`, `_get_pricelist_price`, then the pricelist rule's `_compute_price` (`addons/sale/models/sale_order_line.py:835`, `addons/sale/models/sale_order_line.py:856`, `addons/product/models/product_pricelist_item.py:546`).
- `_compute_discount` fills `discount` only with the "Discount on lines" group and a rule that shows a discount (`addons/sale/models/sale_order_line.py:1015`, `addons/sale/models/product_pricelist_item.py:8`). Changing the pricelist in the form recomputes through `_recompute_prices` (`addons/sale/models/sale_order.py:1817`).
- Totals: each line goes through `account.tax` helpers (`addons/sale/models/sale_order_line.py:1048`, `addons/sale/models/sale_order.py:726`).
- Send: `action_quotation_send` opens the mail composer with the template from `_find_mail_template` (`addons/sale/models/sale_order.py:1529`).
- Confirm: `action_confirm` checks `_confirmation_error_message`, writes `_prepare_confirmation_values`, runs the `_action_confirm` hook, then locks if the setting is on and mails if context `send_email` is set (`addons/sale/models/sale_order.py:1623`).
- `_action_confirm` is empty in `sale` (`addons/sale/models/sale_order.py:1678`). `sale_stock` launches procurement, `sale_project` creates tasks, `sale_purchase` creates purchase orders (`addons/sale_stock/models/sale_order.py:204`, `addons/sale_project/models/sale_order.py:148`, `addons/sale_purchase/models/sale_order.py:20`).
- Cancel: `action_cancel` refuses locked orders; `_action_cancel` also cancels draft invoices (`addons/sale/models/sale_order.py:1795`). `action_draft` clears the signature (`addons/sale/models/sale_order.py:1520`).
- Delivered quantity: override `_prepare_qty_delivered` and extend `_compute_qty_delivered` dependencies (`addons/sale/models/sale_order_line.py:1151`, `addons/sale_stock/models/sale_order_line.py:178`).
- Stock: `_action_launch_stock_rule` runs for `consu` lines of confirmed, unlocked orders, with values from `_prepare_procurement_values` (`addons/sale_stock/models/sale_order_line.py:271`, `addons/sale_stock/models/sale_order_line.py:379`).
- Invoice: `_create_invoices(final, grouped)` collects `_get_invoiceable_lines`, builds `_prepare_invoice` and `_prepare_invoice_line`, groups by `_get_invoice_grouping_keys`, and creates the moves in sudo (`addons/sale/models/sale_order.py:2035`, `addons/sale/models/sale_order_line.py:2070`).
- `grouped=True` means one invoice per order; the default merges by the grouping keys (`addons/sale/models/sale_order.py:2035`).
- Down payments and the invoice wizard: `sale.advance.payment.inv` (`addons/sale/wizard/sale_make_invoice_advance.py:166`). Global discount wizard: `sale.order.discount` (`addons/sale/wizard/sale_order_discount.py:130`).
- Online payment: `_post_process` marks pending orders sent, confirms once `_is_confirmation_amount_reached`, and can auto-invoice (`addons/sale/models/payment_transaction.py:50`, `addons/sale/models/payment_transaction.py:119`, `addons/sale/models/sale_order.py:2625`).
- Async status mails use the `sale.async_emails` parameter and a cron (`addons/sale/models/sale_order.py:1701`, `addons/sale/const.py:4`).

## Portal

- Lists are `/my/quotes` and `/my/orders`; one order is `/my/orders/<int:order_id>`, public with an access token (`addons/sale/controllers/portal.py:106`, `addons/sale/controllers/portal.py:132`).
- Sign at `/my/orders/<int:order_id>/accept`, decline at `/decline`, pay at `/transaction` (`addons/sale/controllers/portal.py:347`, `addons/sale/controllers/portal.py:407`, `addons/sale/controllers/portal.py:508`). `_has_to_be_signed` and `_has_to_be_paid` decide what is shown (`addons/sale/models/sale_order.py:2387`).
- `sale_management` lets the customer change quantities of optional lines only (`addons/sale_management/controllers/portal.py:10`, `addons/sale_management/models/sale_order_line.py:91`).
- The product and combo configurators are JSON-RPC routes (`addons/sale/controllers/product_configurator.py:9`, `addons/sale/controllers/combo_configurator.py:10`).

## Views, templates, assets, reports

- Form `sale.view_order_form`, search `sale.view_sales_order_filter`, kanban `sale.view_sale_order_kanban` (`addons/sale/views/sale_order_views.xml:68`, `addons/sale/views/sale_order_views.xml:260`, `addons/sale/views/sale_order_views.xml:1103`).
- List base `sale.sale_order_tree`, with primary children `sale.view_order_tree` (orders) and `sale.view_quotation_tree` (quotes). Inherit the base to change both (`addons/sale/views/sale_order_views.xml:113`).
- Actions `sale.action_orders`, `sale.action_quotations`, `sale.action_quotations_with_onboarding` (`addons/sale/views/sale_order_views.xml:1215`). Menu root `sale.sale_menu_root` (`addons/sale/views/sale_menus.xml:4`).
- PDF actions `sale.action_report_saleorder` and `sale.action_report_pro_forma_invoice` (`addons/sale/report/ir_actions_report.xml:4`); the layout is `sale.report_saleorder_document` (`addons/sale/report/ir_actions_report_templates.xml:3`).
- Portal templates: `sale.sale_order_portal_template` (page), `sale.sale_order_portal_content` (document) (`addons/sale/views/sale_portal_templates.xml:125`, `addons/sale/views/sale_portal_templates.xml:658`).
- Line list widget `sol_o2m` and form `js_class` `sale_order_form` (`addons/sale/static/src/js/sale_order_line_field/sale_order_line_field.js:329`, `addons/sale/views/sale_order_views.xml:264`). Bundles are listed in `addons/sale/__manifest__.py`.
- Sales analysis is the SQL model `sale.report`, one `_table_sql` query over lines (`addons/sale/report/sale_report.py:124`).

## Extending from your addon

Depend on `sale_management` (or `sale` alone without the app), inherit the model and call `super()` (`addons/sale_management/__manifest__.py`).

| Goal | Hook |
| --- | --- |
| Block confirmation | `_confirmation_error_message` (`addons/sale/models/sale_order.py:1660`) |
| Act on confirmation | `_action_confirm` (`addons/sale/models/sale_order.py:1678`) |
| Extra invoice values | `_prepare_invoice`, `_prepare_invoice_line` (`addons/sale/models/sale_order.py:1840`, `addons/sale/models/sale_order_line.py:2070`) |
| Change line price | `_get_display_price`, `_get_pricelist_kwargs`, `_get_product_price_context` (`addons/sale/models/sale_order_line.py:856`) |
| Freeze a field on locked orders | `_get_protected_fields` (`addons/sale/models/sale_order_line.py:1938`) |
| New report column | a readonly field on `sale.report` plus `_select_dict(table)`, as in `addons/sale_margin/report/sale_report.py:14` |
| Lines shown on PDF and portal | `_get_order_lines_to_report` (`addons/sale/models/sale_order.py:2324`) |

Prefer these anchors in `sale.view_order_form`: groups `sale_header`, `partner_details`, `order_details`, pages `order_lines` and `other_information`, list `sol_list`, div `button_box`, and on the second page `confirmation_info`, `sales_person`, `sale_info`, `sale_shipping`, `sale_reporting` (`addons/sale/views/sale_order_views.xml:260`). Example view, following `addons/sale_management/views/sale_order_views.xml:4`:

```xml
<record id="view_order_form" model="ir.ui.view">
    <field name="name">sale.order.form.inherit.my_addon</field>
    <field name="model">sale.order</field>
    <field name="inherit_id" ref="sale.view_order_form"/>
    <field name="arch" type="xml">
        <group name="order_details" position="inside">
            <field name="x_my_field"/>
        </group>
    </field>
</record>
```

- In the PDF, anchor on `informations`, `th_description`, `th_quantity`, `th_priceunit` (`addons/sale/report/ir_actions_report_templates.xml:58`).
- On the portal, anchor on `sales_order_table`, rows named `tr_product` or `sidebar_loyalty_anchor` (`addons/sale/views/sale_portal_templates.xml:270`, `addons/sale/views/sale_portal_templates.xml:861`, `addons/sale_management/views/sale_portal_templates.xml:40`).

## Access rights

- Groups: `sales_team.group_sale_salesman` (own documents), `group_sale_salesman_all_leads` (all), `group_sale_manager` (administrator) (`addons/sales_team/security/sales_team_security.xml`).
- Rights and record rules are one file of `ir.access` rows: id, name, model, group, operation letters, domain (`addons/sale/security/ir.access.csv`). Group rows grant and add up; rows without a group restrict everyone, such as multi-company (`odoo/addons/base/models/ir_access.py:69`).
- "Own" means `user_id` (orders) or `salesman_id` (lines) is the user or empty. Portal users read orders of their commercial partner; accounting groups read, and invoicing users also update. Salesmen cannot delete orders; only `group_sale_manager` can (`addons/sale/security/ir.access.csv`).
- Feature groups such as `sale.group_auto_done_setting` are toggled from settings (`addons/sale/security/res_groups.xml`, `addons/sale/wizard/res_config_settings.py:10`).
- Give your own models rows in `addons/<module>/security/ir.access.csv` and follow `.claude/skills/odoo-security/SKILL.md`.

## Tests

- Base classes: `SaleCommon` (`addons/sale/tests/common.py:10`) and `TestSaleCommon` with accounting (`addons/sale/tests/common.py:59`); `SaleManagementCommon` in `addons/sale_management/tests/common.py:6`.
- Good starting points are `addons/sale/tests/test_sale_prices.py`, `addons/sale/tests/test_sale_to_invoice.py` and `addons/sale_management/tests/test_sale_order.py`. Most classes are tagged `post_install`, `-at_install`.
- JS unit tests are `addons/sale/static/tests/*.test.js`; tours are in `addons/sale/static/tests/tours/*`.

Run on a throwaway database and a free port; `--test-tags` enables tests (`odoo/tools/config.py:324`).

```
uv run python odoo-bin -c odoo.conf -d sale_test --http-port 8070 -i sale_management --test-tags /sale,/sale_management --stop-after-init
```

## Pitfalls

- Do not write `tax_id`, `product_uom`, state `done` or `<tree>` views from older Odoo (`addons/sale/models/sale_order.py:26`, `addons/sale/models/sale_order_line.py:202`, `addons/sale/views/sale_order_views.xml:113`).
- Do not add the old model access CSV or `ir.rule` records; use `ir.access` rows (`addons/sale/security/ir.access.csv`).
- Constraints are `models.Constraint` attributes (`addons/sale/models/sale_order.py:51`).
- There is no optional-products order model: optional lines are sections with `is_optional` (`addons/sale_management/models/sale_order_line.py:11`, `addons/sale_management/models/sale_order_line.py:79`).
- `action_confirm` may return an action dict, not `True`: keep the value of `super()` (`addons/sale_loyalty/models/sale_order.py:196`).
- Portal and payment confirm through `_validate_order` or `action_confirm` with `send_email`, often as sudo or public: put logic in `_action_confirm`, not in a button (`addons/sale/controllers/portal.py:347`, `addons/sale/models/payment_transaction.py:119`).
- Confirmed orders reject a `pricelist_id` write and deletion of most lines (sections, notes and uninvoiced down payments can go); set quantity to 0 instead (`addons/sale/models/sale_order.py:1501`, `addons/sale/models/sale_order_line.py:2006`).
- `write()` of `price_unit` marks the price as manual, so later recomputes keep it. `create()` with `price_unit` does not: it copies the value to `technical_price_unit`, so a later quantity, unit or product change can overwrite it (`addons/sale/models/sale_order_line.py:771`, `addons/sale/models/sale_order_line.py:1863`).
- Loops over `order_line` must skip `display_type` lines and handle `is_downpayment` (`addons/sale/models/sale_order.py:1967`).
- Read system parameters with typed getters such as `get_bool` and `get_int` (`addons/sale/models/sale_order.py:1597`).
- General Python and XML rules are in `.claude/skills/odoo-guidelines/SKILL.md`; JS and SCSS rules in `.claude/skills/odoo-web-guidelines/SKILL.md`.
