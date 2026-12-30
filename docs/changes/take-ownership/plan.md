# Plan: Take Ownership

Built from `intent.md` and `docs/specs/take_ownership.md`.

## Files that change

New, all in `addons/take_ownership/`:

- `__init__.py`, `__manifest__.py` (depends on `website_sale`)
- `models/__init__.py`, `models/product_template.py`: `condition_grade`, `battery_health`, `photo_credit`
- `views/product_views.xml`: forms, short "New product" form, lists, kanbans, search
- `views/website_sale_templates.xml`: grade, battery health and photo credit on the product page
- `views/webclient_templates.xml`: browser theme color
- `static/src/fields/grade_badge/`: badge widget (JS and SCSS)
- `static/src/scss/`: brand variables, fonts, styles
- `static/fonts/`: Instrument Sans and JetBrains Mono, with their OFL licences
- `static/img/`: the ten photos and a copy of `CREDITS.md`
- `data/product_demo.xml`: categories, devices, archiving of Odoo's demo products
- `tests/__init__.py`, `tests/test_product.py`, `tests/test_demo_data.py`, `tests/test_website_sale.py`

Existing:

- `README.md`: add `take_ownership` to the setup command
- `docs/specs/modules.md`: regenerated with `docs/tools/gen_modules.py`
- `docs/specs/`: only where the build differs from the spec

## Order of work

Each step ends with its check passing before the next one starts. Checks run on `ownership_test`.

1. Manifest, fields and their tests. Check: the addon installs and the field tests pass.
2. Back office views and badge widget. Check: every view loads and shows the fields in the browser.
3. Demo data, photos and credits. Check: demo tests pass and the log has no "demo data failed" warning.
4. Web shop template and its test. Check: the shop test passes.
5. Brand fonts, colors, navbar and theme color. Check: screenshots, including graph and pivot views.
6. Docs: README, `modules.md`, then `check_paths.py` with 0 problems.
7. Back up the shop database with `pg_dump`, install with `--with-demo`, take the screenshots.

## Risks

- A failed demo file only logs a warning, so the install looks fine. The demo tests fail rather than skip.
- Installing on the shop database archives its demo products. The backup in step 7 covers this.
- Demo products are archived with `write`, since `action_archive` refuses products in a combo. New demo products in a later Odoo update would be missed.
- The goods-only rule needs `type` in each form; the short "New product" form lacks it, so it is added hidden.
- The same battery field appears twice on the form (input and bar). Check that typing updates the bar and saves.
- Brand variables depend on load order and can make text unreadable. Check links, buttons and badges by eye.
- Fonts have to be downloaded from the Google Fonts repository.
- A server I did not start is running on port 8069. I will use port 8070, and ask you to restart yours after step 7.
- `websocket-client` is not installed, so Odoo's browser tests would be skipped. This plan uses none; the look is checked by screenshot.

## Proof

### Tests

`uv run python odoo-bin -c odoo.conf -d ownership_test -i take_ownership --with-demo --test-tags /take_ownership --http-port 8070 --stop-after-init` (`-u` after the first run), then `uvx ruff check addons/take_ownership`. The log's test count must match the list below.

- Goods form cannot be saved without a grade; a service form can
- Goods created in code without a grade are accepted
- Changing type from Goods clears the grade
- Duplicating a product leaves the grade empty
- Battery health below 0 or above 100 is rejected
- Searching and grouping by grade return the right products
- The short "New product" form requires a grade
- Ten devices exist, published, each with photo, price, grade, category and credit
- Laptops, phones and tablets have a battery figure; accessories do not
- Odoo's demo products are archived; only the ten devices, "Standard delivery" and "Donation" are active
- A visitor's product page shows grade, battery health and credit
- A product with no battery figure or credit leaves those lines out

### Screenshots

Saved in `docs/changes/take-ownership/screenshots/`, from the shop database:

1. Product form, a phone with grade and battery bar
2. Product form, an accessory with no battery bar
3. Product list
4. Product kanban
5. Search filtered by one grade, and grouped by grade
6. "New product" dialog
7. Shop grid showing only our devices
8. Shop product page with grade, battery health and credit
9. A graph view, for navbar, fonts and colors
