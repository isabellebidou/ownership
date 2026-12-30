# Take Ownership addon

The shop's own addon: condition grade and battery health on products, photo credits, sample devices, and the back office brand. It was designed in `docs/changes/take-ownership/intent.md`. Read this before changing anything in `addons/take_ownership/__manifest__.py`.

## Layout

It depends on `website_sale`, which brings in `sale`, `product` and `web` (`addons/take_ownership/__manifest__.py`, `addons/website_sale/__manifest__.py`).

| Path | Content |
|---|---|
| `addons/take_ownership/models/product_template.py` | The new fields, added to `product.template` |
| `addons/take_ownership/views/product_views.xml` | Back office form, list, kanban and search changes |
| `addons/take_ownership/views/website_sale_templates.xml` | Web shop product page |
| `addons/take_ownership/views/webclient_templates.xml` | Browser theme color |
| `addons/take_ownership/static/src/fields` | Grade badge widget |
| `addons/take_ownership/static/src/scss` | Brand variables, fonts and styles |
| `addons/take_ownership/static/fonts` | Font files and their licences |
| `addons/take_ownership/data/product_demo.xml` | Sample devices and archiving of Odoo's demo products |
| `addons/take_ownership/static/img` | Device photos, with a copy of the credits from `docs/photos/CREDITS.md` |
| `addons/take_ownership/tests` | Python tests |

The addon adds no model, so it needs no access rows of its own. Visitors read the new fields through the existing product access (`addons/website_sale/security/ir.access.csv`).

## Fields

| Field | Type | Values |
|---|---|---|
| `condition_grade` | Selection, on the template | `a` A (like new), `b` B (light wear), `c` C (visible wear), `parts` Parts (for repair) (`addons/take_ownership/models/product_template.py`) |
| `battery_health` | Integer, on the template | 0 to 100, enforced by a database constraint; 0 means not recorded (`addons/take_ownership/models/product_template.py`) |
| `photo_credit` | Html, on the template | Author, licence and source of the product photo; empty for the shop's own photos (`addons/take_ownership/models/product_template.py`) |

- Variants read both fields through the template, so all variants of a product share one grade. Devices of one model in different grades are separate products (`addons/product/models/product_product.py:15`).
- The grade is required in forms when the type is Goods (`consu`). It is not required in the database, so goods that existed before the install stay valid until someone edits them in a form (`addons/take_ownership/views/product_views.xml`).
- Code, imports, the API and creating a product by name from another document can still create goods with no grade (`addons/take_ownership/views/product_views.xml`, `docs/changes/take-ownership/intent.md`).
- The grade starts empty on new products and is not copied when a product is duplicated (`addons/take_ownership/models/product_template.py`).
- Services and combos have no grade. Changing a product's type away from Goods clears it, and both fields are hidden (`addons/take_ownership/models/product_template.py`).

## Back office views

All changes are in `addons/take_ownership/views/product_views.xml`.

| Inherited view | Change |
|---|---|
| `product.product_template_form_view` | Grade badge, grade choice, battery health input and bar, photo credit; reaches the template and variant forms (`addons/product/views/product_views.xml:35`) |
| `product.product_product_view_form_normalized` | Grade choice in the short form, which the website's "New product" dialog also uses (`addons/website_sale/views/product_product_add.xml:4`) |
| `product.product_template_tree_view`, `product.product_product_tree_view` | Grade badge and battery bar columns (`addons/product/views/product_template_views.xml:3`, `addons/product/views/product_views.xml:424`) |
| `product.product_template_kanban_view`, `product.product_kanban_view` | Grade badge on the card (`addons/product/views/product_template_views.xml:132`, `addons/product/views/product_views.xml:631`) |
| `product.product_template_search_view` | A filter per grade and group by grade; the variant search inherits it (`addons/product/views/product_views.xml:316`, `addons/product/views/product_views.xml:373`) |

- The badge is a small widget based on Odoo's badge field. Odoo's badge colors come from decorations or its own palette, which do not cover the four brand colors needed here (`addons/web/static/src/views/fields/badge/badge_field.js`, `addons/take_ownership/static/src/fields`).
- Badge colors: A Sea Green, B Marigold, C Coral, all with Midnight text; Parts Midnight with white text, chosen over the brand's fourth color, Cerulean, for readable contrast (`.claude/skills/brand/SKILL.md`, `addons/take_ownership/static/src/scss`).
- Battery health is typed in a plain number input. The progress bar is read only and hidden at 0, in the form and the list (`addons/web/static/src/views/fields/progress_bar/progress_bar_field.xml`, `addons/take_ownership/views/product_views.xml`).

## Web shop

- The product page shows "Condition" with the grade and its description, and "Battery health" with the percentage, as plain text under the product name (`addons/take_ownership/views/website_sale_templates.xml`, `addons/website_sale/templates/product_page_templates.xml:486`).
- A line is left out when its value is empty or 0. Neither value depends on the variant, so no JavaScript refresh is needed (`addons/take_ownership/views/website_sale_templates.xml`).
- The shop's theme is unchanged, so the brand styles are not loaded in `web.assets_frontend` (`addons/take_ownership/__manifest__.py`).

## Photo credits

Several sample photos are licensed CC BY-SA, so the shop shows the credit with the product (`docs/photos/CREDITS.md`).

- The product page shows `photo_credit` as a small line under the product details, only when it is filled in (`addons/take_ownership/views/website_sale_templates.xml`).
- The sample data fills it for all ten devices with the author, a licence link, a source link and a note that the photo was resized (`addons/take_ownership/data/product_demo.xml`, `docs/photos/CREDITS.md`).
- It does not follow the image. Staff who replace a photo change or clear the credit on the product form (`addons/take_ownership/views/product_views.xml`).

## Brand

The values come from `.claude/skills/brand/SKILL.md`. They apply to the back office only; the login page, the website and reports keep Odoo's look (`addons/web/__manifest__.py:159`).

| Element | Value |
|---|---|
| Navbar and browser theme color | Midnight `#073B4C` (`addons/take_ownership/static/src/scss`, `addons/take_ownership/views/webclient_templates.xml`) |
| Primary buttons | Sea Green `#06D6A0` with Midnight text (`addons/take_ownership/static/src/scss`) |
| Links and body text | Midnight, because Sea Green is too light for small text on white (`.claude/skills/brand/SKILL.md`) |
| Status colors | Success Sea Green, warning Marigold, information Cerulean, alert Raspberry (`addons/take_ownership/static/src/scss`) |
| Page and panels | `#F0F4F5` page, white rounded panels without outlines (`addons/take_ownership/static/src/scss`) |
| Fonts | Instrument Sans for headings and body, JetBrains Mono for numbers and identifiers (`addons/take_ownership/static/fonts`) |

- Font files are shipped in the addon, not loaded from Google at run time (`.claude/skills/odoo-web-guidelines/guidelines/assets.md`).
- The variables go in both `web.assets_backend` and `web.assets_backend_lazy`, so graph and pivot views match (`addons/web/__manifest__.py:127`). The method is in [web client](web_client.md).
- There is no dark mode here, so the brand's dark surfaces are not used (`addons/web/models/ir_http.py:78`).

## Sample data

It is demo data, in `addons/take_ownership/data/product_demo.xml`.

- Ten devices from `docs/photos/CREDITS.md`, published in the shop, each with a photo, price and grade, and a battery figure for laptops, phones and tablets (`addons/take_ownership/data/product_demo.xml`).
- Laptops, Phones, Tablets and Accessories exist as product categories and as eCommerce categories (`addons/take_ownership/data/product_demo.xml`).
- The demo products of `product`, `sale`, `website_sale` and `delivery`, including services and the combo, are archived (`addons/take_ownership/data/product_demo.xml`).
- "Standard delivery" and "Donation" stay active. They are regular data of their modules, not demo products (`addons/delivery/data/delivery_data.xml:7`, `addons/website_sale/data/donation_data.xml:9`).
- Demo products from modules installed later are not archived (`addons/take_ownership/data/product_demo.xml`).

## Install and test

Demo data loads only when the install command has `--with-demo`, even on a database that already has demo data (`odoo/modules/loading.py:213`, `odoo/orm/registry.py:232`).

```
uv run python odoo-bin -c odoo.conf -i take_ownership --with-demo --stop-after-init
```

- Without the flag, a later `-u` does not add the sample data (`odoo/modules/loading.py:220`).
- If a demo file fails, the install still succeeds and only logs a warning, so read the log (`odoo/modules/loading.py:63`).

Test in a separate database, with the tests in `addons/take_ownership/tests`:

```
uv run python odoo-bin -c odoo.conf -d ownership_test -i take_ownership --with-demo --test-tags /take_ownership --http-port 8070 --stop-after-init
```

The tag syntax is in `odoo/tests/tag_selector.py`.

## Not covered

- Grades do not appear on quotes, orders, invoices or PDFs (`docs/changes/take-ownership/intent.md`).
- The point of sale, the logo and grades per serial number are also outside this addon (`docs/changes/take-ownership/intent.md`).
