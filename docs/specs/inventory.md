# Inventory

Covers stock operations in `addons/stock`, stock valuation in `addons/stock_account` and the sales to delivery link in `addons/sale_stock`: transfers, moves, quants, locations, warehouses, routes and rules, lots and serials, storability and valuation.

## Modules

| Module | Role |
| --- | --- |
| stock | The Inventory app. Depends on product, barcodes_gs1_nomenclature, digest (`addons/stock/__manifest__.py`) |
| stock_account | Valuation and accounting entries. Auto-installs with stock and account (`addons/stock_account/__manifest__.py`) |
| sale_stock | Deliveries from sales orders, returns. Auto-installs with sale and stock_account (`addons/sale_stock/__manifest__.py`) |

Related bridge modules (purchase_stock, stock_delivery, website_sale_stock and others) are listed in `docs/specs/modules.md`.

## Models and key fields

| Model | What it is and key fields |
| --- | --- |
| stock.picking | Transfer: `state`, `move_ids`, `move_line_ids`, `picking_type_id`, locations (`addons/stock/models/stock_picking.py:17`) |
| stock.picking.type | Operation type: `code`, `reservation_method`, `create_backorder`, default locations (`addons/stock/models/stock_picking_type.py:46`) |
| stock.move | Demand to move a product: `product_uom_qty` (demand), `quantity`, `uom_id`, `picked`, `procure_method`, `move_orig_ids`, `move_dest_ids`, `rule_id`, `reference_ids` (`addons/stock/models/stock_move.py:17`) |
| stock.move.line | Detail of what moves: `quantity`, `lot_id` or `lot_name`, `package_id`, `result_package_id`, `owner_id` (`addons/stock/models/stock_move_line.py:16`) |
| stock.quant | On-hand stock per product, location, lot, package, owner: `quantity`, `reserved_quantity`, `inventory_quantity` (`addons/stock/models/stock_quant.py:20`) |
| stock.location | Tree (`location_id`, `parent_path`); `usage` is supplier, view, internal, customer, inventory, production or transit (`addons/stock/models/stock_location.py:13`) |
| stock.route | Set of rules; selectable on product, category, warehouse, package type (`addons/stock/models/stock_location.py:512`) |
| stock.rule | `action` is pull, push or pull_push; source and destination locations, `procure_method` (`addons/stock/models/stock_rule.py:42`) |
| stock.warehouse | `lot_stock_id`, `reception_steps`, `delivery_steps`, per-step locations, operation types, routes (`addons/stock/models/stock_warehouse.py:23`) |
| stock.warehouse.orderpoint | Reordering rule: `trigger`, `product_min_qty`, `product_max_qty` (`addons/stock/models/stock_orderpoint.py:22`) |
| stock.lot | Lot or serial number of a product (`addons/stock/models/stock_lot.py:24`) |
| stock.package | Package, can be nested with `parent_package_id` (`addons/stock/models/stock_package.py:18`) |
| stock.reference | Links moves and transfers that serve the same document (`addons/stock/models/stock_reference.py:4`) |
| stock.putaway.rule, product.removal | Putaway and removal strategies (`addons/stock/models/product_strategy.py:9`) |
| stock.picking.batch | Batch and wave transfers, part of stock itself (`addons/stock/models/stock_picking_batch.py:13`) |
| product.value | Manual revaluation record (`addons/stock_account/models/product_value.py:4`) |
| return.reason | Reason for a customer return (`addons/sale_stock/models/return_reason.py:6`) |

## Storability and product quantities

- `type` 'consu' is a physical good; only `is_storable` (label "Track Inventory") goods are meant to hold stock. `is_storable` is forced off for other types (`addons/product/models/product_template.py:138`, `addons/product/models/product_template.py:489`).
- `tracking` is 'lot', 'serial' or False (False on a storable product means quantity only). The form edits `store_by` ('untracked', 'quantity', 'lot', 'serial'), which writes `is_storable` and `tracking` (`addons/stock/models/product.py:830`, `addons/stock/models/product.py:1044`).
- `qty_available`, `free_qty`, `incoming_qty`, `outgoing_qty`, `virtual_available` are computed, not stored, and depend on context such as `location` and `warehouse_id` (`addons/stock/models/product.py:44`).

## Main flows

- Transfer lifecycle: `action_confirm` (move `_action_confirm`), `action_assign` (move `_action_assign`, reservation), `button_validate` (picking `_action_done`, then move `_action_done`), `action_cancel` (`addons/stock/models/stock_picking.py:798`, `addons/stock/models/stock_picking.py:1209`, `addons/stock/models/stock_move.py:2356`).
- `button_validate` may return an action (backorder or other wizard) instead of True; callers must handle it. `_pre_action_done_hook` marks all moves `picked` if some have a quantity and none is picked (`addons/stock/models/stock_picking.py:1305`).
- Move `_action_done` skips moves that are not `picked` or have zero quantity, creates backorders, moves quants through move lines, applies push rules, then reserves the next moves in the chain (`addons/stock/models/stock_move.py:2356`, `addons/stock/models/stock_move_line.py:594`).
- Picking `state` is computed from its moves; do not write it (`addons/stock/models/stock_picking.py:330`).
- Procurement: build `stock.rule.Procurement` tuples and call `stock.rule.run()`, which finds a rule with `_get_rule` and dispatches to `_run_<action>` (pull_push runs as pull) (`addons/stock/models/stock_rule.py:428`).
- Rule search order: explicit routes, packaging routes, product and category routes, warehouse routes (`addons/stock/models/stock_rule.py:518`).
- `_run_pull` creates moves as superuser and confirms them; `_action_confirm` then groups them into transfers with `_assign_picking`. Push rules run through `_push_apply` (`addons/stock/models/stock_rule.py:262`, `addons/stock/models/stock_move.py:1631`, `addons/stock/models/stock_move.py:1275`).
- The scheduler cron runs `run_scheduler`: reordering rules, reservation of pending moves, quant cleanup (`addons/stock/data/stock_sequence_data.xml:55`, `addons/stock/models/stock_rule.py:684`).
- Quants change through `_update_available_quantity` and `_update_reserved_quantity`; `_gather` applies the removal strategy (`addons/stock/models/stock_quant.py:1078`, `addons/stock/models/stock_quant.py:811`).
- Inventory adjustment: set `inventory_quantity` on a quant and call `action_apply_inventory`, which creates the moves. In `inventory_mode`, writing protected quant fields raises (on inventory-loss quants the write is silently ignored) (`addons/stock/models/stock_quant.py:473`, `addons/stock/models/stock_quant.py:392`).
- Scrap is a `stock.move` flagged `is_scrap`, processed by `action_scrap`; `picking.move_ids` excludes it (`addons/stock/models/stock_move.py:2993`, `addons/stock/models/stock_picking.py:96`).
- Returns: `action_return` calls `_create_return`, which copies the transfer directly (`addons/stock/models/stock_picking.py:842`, `addons/stock/models/stock_picking.py:1009`).

## Sales to delivery (sale_stock)

- Order confirmation calls `_action_launch_stock_rule` on the lines; so do later line creation and quantity changes on a confirmed order (`addons/sale_stock/models/sale_order.py:204`, `addons/sale_stock/models/sale_order_line.py:240`).
- Procurement values (dates, routes, warehouse, partner, `sale_line_id`) come from `_prepare_procurement_values` (`addons/sale_stock/models/sale_order_line.py:271`).
- Delivered quantity uses `qty_delivered_method` 'stock_move', computed in `_prepare_qty_delivered` from done moves (`addons/sale_stock/models/sale_order_line.py:185`).
- Portal customers request returns through routes such as "/my/order/return_data" (`addons/sale_stock/controllers/return_order.py:16`).

## Valuation (stock_account)

- Costing method: standard, average or fifo, on company (`cost_method`) and category (`property_cost_method`). Valuation is periodic (at closing) or real_time (at invoicing) (`addons/account/models/company.py:343`, `addons/account/models/product.py:30`, `addons/stock_account/models/product.py:751`).
- Value is stored on the move (`value`, `is_in`, `is_out`) and set by `_set_value` when the move is done. Product `total_value` and `avg_cost` are computed (`addons/stock_account/models/stock_move.py:248`, `addons/stock_account/models/stock_move.py:356`, `addons/stock_account/models/product.py:99`).
- A journal entry is created at move validation only for a storable, valued, real_time move where a source or destination location has `valuation_account_id` (`addons/stock_account/models/stock_move.py:768`).
- Posting an invoice or bill revalues the linked incoming moves; `lot_valuated` values each lot separately (`addons/stock_account/models/account_move.py:36`, `addons/stock_account/models/product.py:24`).

## Views, reports and assets

| XML id | Use |
| --- | --- |
| stock.view_picking_form, stock.vpicktree, stock.view_picking_internal_search | Transfer form, list, search (`addons/stock/views/stock_picking_views.xml:169`) |
| stock.view_move_form, stock.view_picking_move_tree, stock.view_stock_move_operations | Move views (`addons/stock/views/stock_move_views.xml:301`) |
| stock.product_template_form_view_stock | Inventory part of the product form (`addons/stock/views/product_views.xml:167`) |
| stock.view_location_form, stock.view_warehouse, stock.view_stock_rule_form | Configuration forms (`addons/stock/views/stock_location_views.xml:11`, `addons/stock/views/stock_warehouse_views.xml:4`, `addons/stock/views/stock_rule_views.xml:38`) |
| stock.stock_location_route_form_view | Route form (`addons/stock/views/stock_location_views.xml:188`) |
| stock.view_production_lot_form, stock.view_stock_quant_form | Lot and quant forms (`addons/stock/views/stock_lot_views.xml:3`, `addons/stock/views/stock_quant_views.xml:244`) |
| sale_stock.view_order_form_inherit_sale_stock | Delivery button, warehouse, routes on sales orders (`addons/sale_stock/views/sale_order_views.xml:4`) |
| stock.report_delivery_document, stock.report_picking | Delivery slip and picking operations reports (`addons/stock/report/report_deliveryslip.xml:3`, `addons/stock/report/report_stockpicking_operations.xml:5`) |

Frontend code is bundled into `web.assets_backend` from `addons/stock/static/src/` (the forecast graph is lazy loaded). It registers field widgets such as `stock_move_one2many`, `forecast_widget` and `sml_x2_many` (`addons/stock/__manifest__.py`, `addons/stock/static/src/views/picking_form/stock_move_one2many.js:87`).

## Extending from a custom addon

Add `stock`, `stock_account` or `sale_stock` to `depends`, then inherit. Follow `.claude/skills/odoo-guidelines/SKILL.md`; for code under static, `.claude/skills/odoo-web-guidelines/SKILL.md`.

- Transfer form anchors: `page[@name='operations']`, `page[@name='extra']`, `group[@name='other_infos']`, `page[@name='note']`, `div[@name='button_box']` (`addons/stock/views/stock_picking_views.xml:169`).
- Product form anchors: `group[@name='operations']` and `group[@name='traceability']` are added by `stock.product_template_form_view_stock`; `page[@name='inventory']` comes from the product module (`addons/stock/views/product_views.xml:167`).
- Delivery slip anchors: `div[@name='div_sched_date']`, `table[@name='stock_move_table']`; see the example inheritance in `addons/sale_stock/report/stock_report_deliveryslip.xml`.
- Carry a custom value from a procurement to the move by returning its name from `stock.rule._get_custom_move_fields` (`addons/stock/models/stock_rule.py:292`, `addons/sale_stock/models/stock.py:252`).
- Add values to sales procurements by overriding `_prepare_procurement_values`; move-to-move values come from the same-named method on `stock.move` (`addons/sale_stock/models/sale_order_line.py:271`, `addons/stock/models/stock_move.py:1914`).
- React to validation by extending `_action_done` on the move or picking, calling super and using its result (`addons/stock_account/models/stock_move.py:248`, `addons/sale_stock/models/stock.py:301`).
- A new rule action needs a `selection_add` on `action` and a matching `_run_<action>` method (`addons/stock/models/stock_rule.py:428`).

The inheritance looks like this, using anchors from `addons/stock/views/stock_picking_views.xml`.

```xml
<record id="view_picking_form" model="ir.ui.view">
    <field name="name">stock.picking.form.my_addon</field>
    <field name="model">stock.picking</field>
    <field name="inherit_id" ref="stock.view_picking_form"/>
    <field name="arch" type="xml">
        <group name="other_infos" position="inside">
            <field name="x_my_field"/>
        </group>
    </field>
</record>
```

## Access rights

- Groups: stock.group_stock_user and stock.group_stock_manager; feature groups such as group_stock_multi_locations, group_production_lot, group_tracking_lot, group_adv_location (`addons/stock/security/stock_security.xml`).
- Access is in `ir.access` CSV files. A row with a group grants; a row without a group (multi-company) restricts. A new model needs its own rows (`addons/stock/security/ir.access.csv`, `odoo/addons/base/models/ir_access.py:128`).
- Stock users can create, read and update moves but not delete them (`addons/stock/security/ir.access.csv`).
- sale_stock adds salesman access to transfers and portal read access to the customer's transfers (`addons/sale_stock/security/ir.access.csv`).
- See `.claude/skills/odoo-security/SKILL.md` before adding `sudo()` or routes.

## Tests

Tests are in `addons/stock/tests/`, `addons/stock_account/tests/` and `addons/sale_stock/tests/`; shared setup is in `addons/stock/tests/common.py`.

Run by tag on a throwaway database, on another port if 8069 is taken. `--test-tags` enables tests and implies stop-after-init (`odoo/tools/config.py:344`). These commands were not run while writing this.

```sh
uv run python odoo-bin -c odoo.conf -d stock_test -i sale_stock --with-demo --test-tags /stock,/stock_account,/sale_stock --http-port 8070
uv run python odoo-bin -c odoo.conf -d stock_test -u stock --test-tags /stock:TestLotSerial --http-port 8070
```

## Pitfalls

- There is no `procurement.group`: use `stock.reference` and `reference_ids` (`addons/stock/models/stock_reference.py:4`).
- Unit fields are `uom_id` on moves and move lines, not `product_uom` (`addons/stock/models/stock_move.py:68`).
- Done quantity is `quantity` plus the `picked` flag; there is no `quantity_done` or `qty_done` field (`addons/stock/models/stock_move.py:121`, `addons/stock/models/stock_move_line.py:39`).
- Packages are `stock.package`, not `stock.quant.package` (`addons/stock/models/stock_package.py:18`).
- Storability is `type` 'consu' plus `is_storable`; do not test `type` for 'product' (`addons/product/models/product_template.py:138`).
- Valuation has no `stock.valuation.layer` model: values live on `stock.move` and `product.value` (`addons/stock_account/models/stock_move.py:31`, `addons/stock_account/models/product_value.py:4`).
- Access rights are ir.access rows with an `operation` column; there are no ir.model.access or ir.rule files here (`addons/stock/security/ir.access.csv`).
- `action_confirm` skips the zero-demand wizard while tests run, so UI behavior can differ (`addons/stock/models/stock_picking.py:798`).
- Never update `stock.quant` quantities with `write`; use moves or an inventory adjustment (`addons/stock/models/stock_quant.py:1036`).
