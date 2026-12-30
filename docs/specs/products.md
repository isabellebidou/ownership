# Products

The product catalog in `addons/product`: templates, variants, attributes, categories, pricelists, images and the product views, plus where other modules extend them. Read this before adding a field, a view change or a price rule to products.

## Modules

- `addons/product/__manifest__.py` defines the models, base views, pricelists and access rights. It depends on `base`, `mail` and `uom`.
- `addons/account/views/product_view.xml` adds taxes and accounts; `addons/sale/views/product_views.xml` adds the Sales form changes and the Sales menu action.
- `addons/stock/models/product.py` and `addons/stock/views/product_views.xml` add stock quantities, tracking and routes.
- `addons/purchase/views/product_views.xml`, `addons/website_sale/views/product_views.xml`, `addons/point_of_sale/views/product_view.xml` and `addons/mrp/views/product_views.xml` add their own fields, views and actions.

## Template and variant

- `product.template` holds the shared definition: name, type, list price, category (`addons/product/models/product_template.py:19`).
- `product.product` is the sellable variant. It uses `_inherits` on the template, so template fields read and write through `product_tmpl_id` (`addons/product/models/product_product.py:15`).
- A field added to the template is available on variants through that delegation. A field added to the variant is not on the template (`addons/product/models/product_product.py:19`).
- `barcode`, `default_code`, `standard_price`, `volume` and `weight` exist on both and are synced by compute and inverse methods (`addons/product/models/product_template.py:732`).
- On a template with several variants, `barcode` and `default_code` are independent of the variants, and `standard_price` is left empty (`addons/product/models/product_template.py:426`, `addons/product/models/product_template.py:559`).
- Creating a template creates its variants, unless the context has `create_product_product` set to false (`addons/product/models/product_template.py:827`).
- Archiving a template archives its variants. A product used in a combo cannot be archived (`addons/product/models/product_template.py:854`, `addons/product/models/product_template.py:872`).

## Product type and storability

- `type` is `consu` (label "Goods"), `service` or `combo` (`addons/product/models/product_template.py:74`).
- Stock-managed goods are `type` = `consu` with `is_storable` true. There is no "storable product" type (`addons/product/models/product_template.py:138`).
- `is_storable` is reset to false when the type is not `consu` (`addons/product/models/product_template.py:489`).
- `stock` adds `tracking` (`lot` or `serial`) and the combined `store_by` field (`untracked`, `quantity`, `lot`, `serial`), which the stock form shows (`addons/stock/models/product.py:830`, `addons/stock/views/product_views.xml:170`).
- A `combo` product needs at least one `combo_ids` entry, a `product.combo` whose items point to variants (`addons/product/models/product_template.py:712`, `addons/product/models/product_combo.py:8`).
- `service_tracking` (defined in `product`) and `service_type` (defined in `sale`) are selections that other modules extend with `selection_add` (`addons/sale/models/product_template.py:12`, `addons/sale_project/models/product_template.py:23`).

## Attributes and variants

- `product.attribute` has `create_variant` (`always`, `dynamic`, `no_variant`) and `display_type` (`addons/product/models/product_attribute.py:24`).
- Values are `product.attribute.value`; `default_extra_price`, `is_custom`, `html_color` and `image` live there (`addons/product/models/product_attribute_value.py:35`).
- A template links an attribute and its values with `product.template.attribute.line` (`addons/product/models/product_template_attribute_line.py:12`).
- Each value on a template is a `product.template.attribute.value`, which holds `price_extra` and exclusions (`addons/product/models/product_template_attribute_value.py:37`).
- `_create_variant_ids` creates, reactivates, deletes or archives variants when `attribute_line_ids` changes. The limit is 1000 new variants unless the parameter `product.dynamic_variant_limit` says otherwise (`addons/product/models/product_template.py:1103`).
- A variant's identity is `combination_indices`. Look one up with `_get_variant_for_combination`; create a dynamic one with `_create_product_variant` (`addons/product/models/product_template.py:1464`, `addons/product/models/product_template.py:1480`).

## Categories, tags, properties, documents

- `product.category` is a tree (`parent_id`, `parent_path`) with `product_properties_definition` (`addons/product/models/product_category.py:8`).
- Per-product custom values are `product_properties`, defined on the category (`addons/product/models/product_template.py:248`).
- Templates have `product_tag_ids`; variants add `additional_product_tag_ids`, and `all_product_tag_ids` covers both (`addons/product/models/product_product.py:134`).
- Attached files are `product.document`, which wraps an attachment (`addons/product/models/product_document.py:8`).
- Vendor prices are `product.supplierinfo`, chosen by `_select_seller` (`addons/product/models/product_supplierinfo.py:8`, `addons/product/models/product_product.py:1303`).

## Images

- The template gets its images from `image.mixin` (`addons/product/models/product_template.py:21`).
- A variant's `image_1920` and smaller sizes return its own `image_variant_1920`, else the template image (`addons/product/models/product_product.py:292`).
- The web shop's extra images are `product.image` records, not part of `product` (`addons/website_sale/models/product_image.py:11`).

## Prices and pricelists

- `list_price` is on the template. A variant's `lst_price` is stored: `list_price` plus `price_extra`, and can be edited by hand (`addons/product/models/product_product.py:45`).
- Editing it writes `list_price` only for a single variant without configurable attributes. A manual `lst_price` is recomputed when `list_price` or the extras change (`addons/product/models/product_product.py:466`).
- `standard_price` (cost) is company dependent on the variant and visible to internal users only (`addons/product/models/product_product.py:95`).
- `product.pricelist` holds rules in `item_ids`; a rule is a `product.pricelist.item` (`addons/product/models/product_pricelist.py:10`, `addons/product/models/product_pricelist_item.py:10`).
- A rule has `applied_on` (computed), `base` (`list_price`, `standard_price`, `pricelist`) and `compute_price` (`discount`, `markup`, `fixed`) (`addons/product/models/product_pricelist_item.py:52`).
- The first applicable rule in the order `applied_on, min_quantity desc, categ_id desc, id desc` wins (`addons/product/models/product_pricelist_item.py:12`).
- Price flow: `_get_product_price` calls `_compute_price_rule`, then `_get_applicable_rules`, `_is_applicable_for` and `_compute_price` (`addons/product/models/product_pricelist.py:159`, `addons/product/models/product_pricelist_item.py:546`).
- To add a price base or a rule condition, override `_compute_base_price`, `_get_applicable_rules_domain` or `_is_applicable_for` (`addons/product/models/product_pricelist_item.py:608`, `addons/product/models/product_pricelist.py:295`).
- A partner's pricelist is `property_product_pricelist`. It is empty when the pricelist feature is off (`addons/product/models/res_partner.py:14`, `addons/product/models/product_pricelist.py:421`).

## Views and actions

Base views are in `addons/product/views/product_template_views.xml` and `addons/product/views/product_views.xml`.

| View XML id (module `product`) | What it is |
|---|---|
| `product_template_form_view` | Form shared by template and variant (`addons/product/views/product_views.xml:35`) |
| `product_template_only_form_view` | Template form, primary child of the shared form, priority 8 (`addons/product/views/product_template_views.xml:56`) |
| `product_normal_form_view` | Variant form, primary child of the shared form (`addons/product/views/product_views.xml:512`) |
| `product_template_tree_view` | Template list (`addons/product/views/product_template_views.xml:3`) |
| `product_template_kanban_view` | Template kanban (`addons/product/views/product_template_views.xml:132`) |
| `product_template_search_view` | Template search (`addons/product/views/product_views.xml:316`) |
| `product_product_tree_view` | Variant list (`addons/product/views/product_views.xml:424`) |
| `product_kanban_view` | Variant kanban, separate from the template kanban (`addons/product/views/product_views.xml:631`) |
| `product_search_form_view` | Variant search, primary child of the template search (`addons/product/views/product_views.xml:373`) |
| `product_view_kanban_catalog`, `product_view_search_catalog` | "Add from catalog" views on orders (`addons/product/views/product_views.xml:735`) |
| `product_category_form_view`, `product_category_list_view` | Category views (`addons/product/views/product_category_views.xml:4`) |

### What the Sales app opens

- Sales, Products, Products is menu `sale.menu_product_template_action`, which opens `sale.product_template_action`, not `product.product_template_action` (`addons/sale/views/sale_menus.xml:47`, `addons/sale/views/product_views.xml:135`).
- Its URL is `/odoo/products`, its context filters on `sale_ok`, and its views are kanban, list, form, activity (`addons/sale/views/product_views.xml:135`).
- Kanban: no view is named, so the default is `product.product_template_kanban_view` with other modules' extensions (`addons/product/views/product_template_views.xml:132`, `odoo/addons/base/models/ir_ui_view.py:705`).
- List: `account.product_template_list_view_sellable_inherit`, an extension of the primary view `product.product_template_list_view_sellable`, itself a child of `product.product_template_tree_view`, so the whole chain is rendered (`addons/account/views/product_view.xml:4`, `addons/product/views/product_template_views.xml:32`).
- Form: the lowest-priority primary form, `product.product_template_only_form_view` (`addons/product/views/product_template_views.xml:56`, `odoo/addons/base/models/ir_ui_view.py:705`).
- Search: `product.product_template_search_view` (`addons/sale/views/product_views.xml:145`).
- Other apps use their own actions, some with other views: `stock.product_template_action_product`, `website_sale.product_template_action_website`, `mrp.product_template_action` (`addons/stock/views/product_views.xml:622`, `addons/website_sale/views/product_views.xml:82`, `addons/mrp/views/product_views.xml:30`).

### Who extends what

- `account`: an Accounting page after `inventory` on the shared form (`addons/account/views/product_view.xml:60`).
- `sale`: `invoice_policy`, additions to the Sales page, and a "Sold" stat button on both template-only and variant forms (`addons/sale/views/product_views.xml:4`, `addons/sale/views/product_views.xml:92`).
- `stock`: replaces the `tracking_and_qty_no_stock` block on the shared form and the `on_hand_qty_kanban` block on the template kanban, and edits the template list and search (`addons/stock/views/product_views.xml:170`, `addons/stock/views/product_views.xml:243`).
- `website_sale`: extends the search, the lists and the template and variant forms, and adds a primary kanban for its own action (`addons/website_sale/views/product_views.xml:70`).

## Take Ownership fields

- `addons/take_ownership/models/product_template.py` adds `condition_grade`, `battery_health` and `photo_credit` to the template.
- `addons/take_ownership/views/product_views.xml` puts them on the forms, lists, kanban cards and search. Rules and view list are in [Take Ownership](take_ownership.md).

## Extend from a custom addon

- Add fields with `_inherit = 'product.template'`; depend on `product`, plus `sale` or `website_sale` if you touch their views (`addons/sale/models/product_template.py:12`).
- Form field on template and variant: inherit `product.product_template_form_view`. Anchors: `group_general`, `group_standard_price`, field `categ_id`, pages `general_information`, `sales`, `inventory`, `div name="button_box"` (`addons/product/views/product_views.xml:35`).
- Template form only (`variants` page, variants button): inherit `product.product_template_only_form_view`. Variant only: `product.product_normal_form_view` (`addons/product/views/product_template_views.xml:56`, `addons/product/views/product_views.xml:512`).
- List: inherit `product.product_template_tree_view`; the change reaches the sellable list that Sales opens. Anchor on a field name such as `default_code` (`addons/product/views/product_template_views.xml:3`).
- Kanban: inherit `product.product_template_kanban_view`. Anchors: field `name`, `div name="on_hand_qty_kanban"`. `stock` replaces that div, so anchor elsewhere (`addons/product/views/product_template_views.xml:172`, `addons/stock/views/product_views.xml:249`).
- Search: inherit `product.product_template_search_view`. Anchors: filters `goods`, `filter_to_sell`, `inactive`, `group_by_type`. The variant search inherits it and replaces fields `name`, `product_tag_ids` and `attribute_line_ids` (`addons/product/views/product_views.xml:316`, `addons/product/views/product_views.xml:373`).
- Variant list, kanban and catalog views are separate records and need their own inheritance (`addons/product/views/product_views.xml:424`, `addons/product/views/product_views.xml:631`).
- Order catalog: order models use `product.catalog.mixin` and their lines `product.catalog.line.mixin` (`addons/product/models/product_catalog_mixin.py:8`, `addons/product/models/product_catalog_line_mixin.py:6`).

Anchor rules are in `.claude/skills/odoo-guidelines/guidelines/xml.md`.

## Access rights

- Internal users (`base.group_user`) read the product models; `product.group_product_manager` creates, edits and deletes. Exceptions: every internal user has full rights on `product.label.layout` and reads only their own `product.attribute.custom.value` records (`addons/product/security/ir.access.csv`).
- Company rules are rows without a group in the same CSV. Odoo 20 uses this one file in place of the old access CSV plus record rules (`addons/product/security/ir.access.csv`).
- Feature groups `product.group_product_variant`, `product.group_product_pricelist` and `product.group_show_uom_price` are switched in Settings; they show or hide UI, and pricelists also affect price behavior (`addons/product/models/product_pricelist.py:421`) (`addons/product/security/product_security.xml`, `addons/product/models/res_config_settings.py:11`).
- A new model needs its own access rows; see `.claude/skills/odoo-security/SKILL.md`.

## Tests

- Python tests are in `addons/product/tests/`. Reuse `ProductCommon` for products and pricelists, and `ProductVariantsCommon` for attributes (`addons/product/tests/common.py`).
- `ProductCommon` runs as a product manager and archives all pricelists; call `_enable_pricelists` or `_enable_variants` when needed (`addons/product/tests/common.py`).
- JavaScript tests and mock models are in `addons/product/static/tests/` (`addons/product/__manifest__.py`).

Run module or class tests with tags (`odoo/tests/tag_selector.py`, `odoo/tools/config.py:324`). Add `--http-port` if a server already uses 8069 (`odoo/tools/config.py:296`).

```
uv run python odoo-bin -c odoo.conf -u product --test-tags /product:TestVariants --stop-after-init --http-port 8070
```

## Pitfalls

- A form for goods cannot be saved without a condition grade, including in tests that use `Form` on a database with the shop's addon (`addons/take_ownership/views/product_views.xml`, `odoo/tests/form.py:27`).
- `type` = `product` and `detailed_type` do not exist; use `consu` with `is_storable` (`addons/product/models/product_template.py:74`).
- Packaging is `uom_ids` on the template, with per-variant barcodes in `product.uom`; there is no `product.packaging` (`addons/product/models/product_template.py:171`, `addons/product/models/product_uom.py`).
- `uom_id` is the single product unit; changing it rewrites the unit on existing records instead of converting quantities (`addons/product/models/product_template.py:848`).
- `product.product` has its own `qty_available`, `standard_price` and `lst_price`; the template values are separate fields, so check which model your view or domain is on (`addons/product/models/product_product.py:104`).
- Quantities exist without `stock`: `qty_available` is a plain company-dependent field in `product`, and `stock` redefines it as computed (`addons/product/models/product_product.py:104`, `addons/stock/models/product.py:49`).
- Do not assume `product_variant_id` is the only variant; check `product_variant_count` (`addons/product/models/product_template.py:195`).
- Template price computation starts from `list_price`, variant computation includes the `lst_price` difference; pass the variant when the combination matters (`addons/product/models/product_template.py:1071`, `addons/product/models/product_product.py:1350`).
- Editing `product.product_template_tree_view` or the shared form changes every primary child view too; check the variant form after a shared-form change (`addons/product/views/product_template_views.xml:36`, `addons/product/views/product_views.xml:517`).
