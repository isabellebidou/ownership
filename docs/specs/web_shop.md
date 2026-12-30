# Web shop

This file covers the eCommerce shop at `/shop`: `addons/website_sale/__manifest__.py` and the parts of `addons/website/__manifest__.py` it relies on. Extend it from your own addon under `addons/`; do not edit these two modules. For the product model itself, start from `addons/website_sale/models/product_template.py`.

## Modules

- `addons/website_sale/__manifest__.py` depends on website, sale, website_payment, website_mail, portal_rating, digest, delivery and html_builder.
- `addons/website/models/website.py:112` defines the `website` model; `addons/website/models/mixins.py:253` and `addons/website/models/mixins.py:795` give records a website and a published flag.
- Optional bridges (stock, loyalty and so on) are separate modules listed in `docs/specs/modules.md`; check that list before adding a feature that may exist.

## Models and fields

| Model | Key fields | Where |
|---|---|---|
| product.template | website_description, description_ecommerce, alternative and accessory products, website_ribbon_id, website_sequence, public_categ_ids, extra images | `addons/website_sale/models/product_template.py:71` |
| sale.order (the cart) | website_id, website_order_line, cart_quantity, only_services | `addons/website_sale/models/sale_order.py:29` |
| website | shop_ppg, shop_ppr, shop_default_sort, product page layout options | `addons/website_sale/models/website.py:112` |
| website | ecommerce_access, account_on_checkout, prevent_sale | `addons/website_sale/models/website.py:212` |
| product.public.category | parent_id, has_published_products, website_description | `addons/website_sale/models/product_public_category.py:45` |
| website.checkout.step | step_href, sequence, button labels, website_id | `addons/website_sale/models/website_checkout_step.py:9` |

## Routes

| Route | Purpose | Handler |
|---|---|---|
| "/shop", "/shop/category/..." and paging | product grid, filters, search | `addons/website_sale/controllers/main.py:316` |
| "/shop/(product)" | product page | `addons/website_sale/controllers/main.py:773` |
| "/website_sale/get_combination_info" | variant data as JSON | `addons/website_sale/controllers/variant.py:15` |
| "/shop/cart", "/shop/cart/add", "/shop/cart/update" | cart page and JSON updates | `addons/website_sale/controllers/cart.py:19` |
| "/shop/checkout", "/shop/address", "/shop/extra_info", "/shop/payment" | checkout steps | `addons/website_sale/controllers/main.py:1200` |
| "/shop/payment/validate", "/shop/confirmation" | finish the order | `addons/website_sale/controllers/main.py:1807` |
| delivery methods and rates | JSON used on checkout | `addons/website_sale/controllers/delivery.py:13` |

- Extend a controller by subclassing `WebsiteSale` or `Cart` and overriding a hook, such as `_prepare_product_values`, `_get_additional_shop_values` or `_cart_values` (`addons/website_sale/controllers/main.py:996`, `addons/website_sale/controllers/main.py:288`, `addons/website_sale/controllers/cart.py:76`).
- The current website is `self.env.website`, read from the `website_id` context key (`odoo/orm/environments.py:306`). The routing layer sets that key for `website=True` routes (`addons/website/models/ir_http.py:184`).
- `request.cart`, `request.pricelist` and `request.fiscal_position` are lazy, sudoed records set on every frontend request (`addons/website_sale/models/ir_http.py:18`).
- JSON routes use `type="jsonrpc"` (`addons/website_sale/controllers/variant.py:9`); `type="json"` is a deprecated alias (`odoo/http/routing_map.py:191`).

## Main flows

- Product page: `_prepare_product_values` picks the variant from the URL, then calls `_get_combination_info` (`addons/website_sale/controllers/main.py:996`, `addons/website_sale/models/product_template.py:854`).
- Add website-only variant data by overriding `_get_additional_combination_info` (`addons/website_sale/models/product_template.py:975`). The result goes to the browser as JSON, so return serializable values (`addons/website_sale/controllers/variant.py:47`).
- Add to cart: the `cart` JS service opens the combo or product configurator if needed, then calls the server (`addons/website_sale/static/src/js/cart_service.js:125`). The server creates the cart if missing and calls `_cart_add` (`addons/website_sale/controllers/cart.py:90`, `addons/website_sale/models/sale_order.py:515`).
- Quantity changes go through `_cart_update_line_quantity`; stock and minimum quantity limits are in `_verify_updated_quantity` (`addons/website_sale/models/sale_order.py:636`, `addons/website_sale/models/sale_order.py:706`).
- Checkout: each checkout page after the cart calls `validate_checkout_progress`, which runs the checks of all earlier steps and redirects to the first one that fails (`addons/website_sale/models/website_checkout_step.py:52`). Override the matching `_check_shop_*_completion` method to add a rule (`addons/website_sale/models/website_checkout_step.py:94`).
- Cart readiness hooks are `_is_cart_ready_for_checkout` and `_is_cart_ready_for_payment` (`addons/website_sale/models/sale_order.py:1277`, `addons/website_sale/models/sale_order.py:1327`).
- Payment: transactions start at "/shop/payment/transaction/(order_id)"; `shop_payment_validate` confirms free orders and resets the cart session (`addons/website_sale/controllers/payment.py:23`, `addons/website_sale/controllers/main.py:1807`).

## Templates and stable anchors

All ids below are prefixed `website_sale.` in the XML (`addons/website_sale/templates/product_page_templates.xml:15`).

| Template | Content and anchors | File |
|---|---|---|
| products | grid page; `#o_wsale_container`, `#o_wsale_products_grid`, `#o_wsale_pager` | `addons/website_sale/templates/shop_page_templates.xml:117` |
| products_item | product tile; `.o_wsale_product_information` | `addons/website_sale/templates/product_tile_templates.xml:7` |
| product_title_and_details | tile name and description; `.o_wsale_product_information_text` | `addons/website_sale/templates/product_tile_templates.xml:167` |
| shop_product_buttons | tile actions; `t[@name='buttons_container']` | `addons/website_sale/templates/product_tile_templates.xml:232` |
| product | product page; `#product_detail`, `#product_details`, `#o_wsale_product_details_content`, `t[@name='variant_info']`, `#o_wsale_product_cta_section`, `#product_full_description` | `addons/website_sale/templates/product_page_templates.xml:15` |
| product_title | name, rating, short description, tags | `addons/website_sale/templates/product_page_templates.xml:486` |
| variants | `li[@name='variant_attribute']`, `input.js_variant_change` | `addons/website_sale/templates/product_page_templates.xml:180` |
| cta_wrapper | `#add_to_cart_wrap`, `button[@name='add_to_cart']`, `#contact_us_wrapper` | `addons/website_sale/templates/product_page_templates.xml:534` |
| cart, cart_lines | `#shop_cart` in cart; `#cart_products`, `.o_cart_product` in cart_lines | `addons/website_sale/templates/checkout/cart_templates.xml:35` |
| checkout_layout, navigation_buttons, total | shared checkout frame; `a[@name='website_sale_main_button']` is in navigation_buttons, `table[@name='cart_total_table']` in total | `addons/website_sale/templates/checkout/checkout_templates.xml:32` |
| checkout, payment, confirmation | `#shop_checkout` in checkout; `#payment_method`, `#address_on_payment` in payment | `addons/website_sale/templates/checkout/address_templates.xml:5`, `addons/website_sale/templates/checkout/payment_templates.xml:5`, `addons/website_sale/templates/checkout/confirmation_templates.xml:5` |

- Optional blocks are inheriting templates toggled with `active`, and pages test them with `is_view_active` (`addons/website_sale/templates/shop_page_templates.xml:583`, `addons/website_sale/templates/product_page_templates.xml:631`). Your override must still work when they are on; the boxed CTA renders the price a second time (`addons/website_sale/templates/product_page_templates.xml:631`).
- The product page also has a specifications section added by `website_sale.product_attributes_body` (`addons/website_sale/templates/product_page_templates.xml:1443`).

## Take Ownership additions

- The product page shows the condition grade and battery health under the product name, and the photo credit under the product details (`addons/take_ownership/views/website_sale_templates.xml`).
- The theme is unchanged. Sample devices and eCommerce categories are demo data, described in [Take Ownership](take_ownership.md) (`addons/take_ownership/data/product_demo.xml`).

## Extending from a custom addon

Depend on website_sale in your manifest, list your XML under `data`, and inherit the template, as in this example (anchor source: `addons/website_sale/templates/product_page_templates.xml:486`).

```xml
<template id="product_title" inherit_id="website_sale.product_title">
    <xpath expr="//h1" position="after">
        <div class="o_my_block" t-field="product.my_field"/>
    </xpath>
</template>
```

- Prefer `name` and `id` anchors from the table above over positions or Bootstrap classes (`.claude/skills/odoo-guidelines/SKILL.md`, `addons/website_sale/templates/product_page_templates.xml:534`).
- Content that depends on the chosen variant must also be refreshed in JavaScript: the server renders only the first state, then `_onChangeCombination` updates the page (`addons/website_sale/static/src/interactions/product_page.js:707`).
- Images, documents, tags and the packaging selector are re-rendered server side on variant change (`addons/website_sale/controllers/variant.py:64`).

## JavaScript and assets

- Frontend behaviour is made of `Interaction` classes with a `selector` and `dynamicContent`, registered in `public.interactions` (`addons/website_sale/static/src/interactions/product_page.js:19`, `addons/website_sale/static/src/interactions/add_to_cart.js:126`).
- Variant switching: `onChangeVariant` updates the URL, calls "/website_sale/get_combination_info" and "/website_sale/get_attribute_images", applies the result and greys out excluded values (`addons/website_sale/static/src/interactions/product_page.js:136`, `addons/website_sale/static/src/interactions/product_page.js:461`).
- To add behaviour, prefer a new Interaction in your addon. If you must change an existing one, the hooks `_getOptionalCombinationInfoParams` and `_getOptionalParams` exist (`addons/website_sale/static/src/interactions/product_page.js:511`, `addons/website_sale/static/src/interactions/add_to_cart.js:60`, `.claude/skills/odoo-web-guidelines/SKILL.md`).
- An interaction that must also run in the website editor is registered in `public.interactions.edit` too (`addons/website_sale/static/src/interactions/scrollable_table.js:49`).
- Shop JS and SCSS go in `web.assets_frontend`, theme variables in `web._assets_primary_variables`, builder options in `website.website_builder_assets` (`addons/website_sale/__manifest__.py`).

## Publishing and multi website

- product.template uses `website.published.multi.mixin`: `is_published` is the stored flag, `website_published` also checks `website_id` against the current website (`addons/website_sale/models/product_template.py:40`, `addons/website/models/mixins.py:795`).
- The shop listing domain is `sale_product_domain`: sale_ok, current website or none, company, and for non-internal users published and a saleable service type (`addons/website_sale/models/website.py:699`).
- Buying is checked separately by `_is_add_to_cart_allowed` (access, active, sale_ok, published, prevent_sale; donation products always pass) (`addons/website_sale/models/product_product.py:165`).
- `_is_published` also lets system administrators through, so test visibility as a public or portal user (`addons/website_sale/models/product_template.py:844`).
- When `ecommerce_access` is "logged_in", public visitors are redirected to login (`addons/website_sale/models/website.py:1176`).
- Each new website gets its own copy of the generic checkout steps (`addons/website_sale/models/website.py:1074`).
- Editing a view in a website context makes a website-specific copy (copy on write), so what a site renders can differ from the XML files (`addons/website/models/ir_ui_view.py:114`).

## Access rights

- Access is defined with `ir.access` records; a row with a group grants, a row without a group restricts (`addons/website_sale/security/ir.access.csv`, `odoo/addons/base/models/ir_access.py:128`).
- Everyone reads published, sellable product.template records; a new model shown in the shop needs its own read row (`addons/website_sale/security/ir.access.csv`).
- website_sale disables the two product pricelist company restrictions and replaces them with website-aware ones (`addons/website_sale/security/ir_access.xml`, `addons/website_sale/security/ir.access.csv`).
- Cart and order records are sudoed for visitors, so check ownership in any new route that takes a record id (`addons/website_sale/models/website.py:845`, `.claude/skills/odoo-security/SKILL.md`).

## Tests

- Python tests live in `addons/website_sale/tests/__init__.py`; most are tagged `post_install`, `-at_install` and build on `WebsiteSaleCommon` (`addons/website_sale/tests/common.py:52`, `addons/website_sale/tests/test_cart.py:22`).
- Tours are browser flows in `addons/website_sale/static/tests/tours/basic_shop_flow.js`, started by `start_tour` from a Python `HttpCase` (`addons/website_sale/tests/test_sale_process.py:96`, `odoo/tests/common.py:2996`).
- Reuse the tour helpers such as `searchProduct`, `addToCart` and `goToCheckout` (`addons/website_sale/static/src/js/tours/tour_utils.js:247`).
- JavaScript unit tests are under `addons/website_sale/static/tests/interactions/popup.test.js` and its neighbours, bundled in `web.assets_unit_tests` (`addons/website_sale/__manifest__.py`).

Run tests on a throwaway database, on a port other than the one in use; the command was not run while writing this (tag syntax: `odoo/tools/config.py:324`).

```
uv run python odoo-bin -c odoo.conf -d ownership_test -i website_sale --with-demo \
    --test-tags /website_sale:TestWebsiteSaleCart --http-port 8070 --stop-after-init
```

On a database that already has the module, use `-u` instead of `-i` (`odoo/modules/loading.py:261`). For your addon use its own name as the tag (`odoo/tools/config.py:324`).

## Pitfalls

- Use `self.env.website`; the older `request.website` idiom does not appear in the shop controllers (`addons/website_sale/controllers/main.py:329`).
- This module has no model access CSV in the old format and no record rules: use `ir.access` records (`addons/website_sale/security/ir.access.csv`).
- Public frontend code uses Interactions, not the older public widgets (`addons/website_sale/static/src/interactions/shop_page.js:192`).
- Checkout order comes from `website.checkout.step` records per website, not from a hard-coded sequence in templates (`addons/website_sale/data/website_checkout_step_data.xml`).
- Cart methods are private and named `_cart_add` and `_cart_update_line_quantity` (`addons/website_sale/models/sale_order.py:515`).
- A tile element wrapped in `website_sale.product_tile_element_visibility` is left out of the DOM for non-editors when its design class is off, so an xpath result inside it may not render (`addons/website_sale/templates/product_tile_templates.xml:340`).
