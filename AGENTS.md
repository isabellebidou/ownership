# AGENTS.md

Odoo 20.0 Community, forked for the Take Ownership shop (`README.md`, `odoo/release.py`).
How Odoo is built: `docs/spec.md`, which links to the area files in `docs/specs/`.

## Rules

- Put changes in your own addons under `addons/`. Leave Odoo's own modules, in `addons/` and `odoo/addons/`, unchanged: extend them by inheritance (`README.md`, `docs/spec.md`).
- Before writing addon code, read the matching skill: `.claude/skills/odoo-guidelines/SKILL.md` (Python and XML), `.claude/skills/odoo-web-guidelines/SKILL.md` (anything under `addons/<module>/static/`), `.claude/skills/odoo-security/SKILL.md`, `.claude/skills/odoo-git/SKILL.md` (commits), `.claude/skills/brand/SKILL.md` (UI work).

## Set up

Needs git, uv and PostgreSQL 16 or later, with a database user `odoo` that can create databases (`README.md`). Platform steps for Mac and Windows are in `README.md`.

Create `odoo.conf` in the repo root with these lines (on Windows add the two extra lines from `README.md`):

```
[options]
db_name = ownership
db_user = odoo
data_dir = .odoo-data
```

Install the packages and create the shop database with the web shop, the shop's own addon and demo data (`README.md`, `requirements.txt`, `addons/take_ownership/__manifest__.py`):

```
uv venv --python 3.12
uv pip install -r requirements.txt
uv run python odoo-bin -c odoo.conf -i take_ownership --with-demo --stop-after-init
```

## Run

- Start the server as a background task, then open http://localhost:8069 and sign in as `admin`, password `admin` (`README.md`).

```
uv run python odoo-bin -c odoo.conf
```

- Stop it by stopping that background task. Do not stop a server you did not start; if port 8069 is taken, add `--http-port 8070` (`odoo/tools/config.py`).

## Update

Add a new addon to the database with `-i`, and apply later changes to its Python, XML, CSV or manifest with `-u`. Then restart your server (`README.md`, `odoo/tools/config.py`):

```
uv run python odoo-bin -c odoo.conf -i <addon> --stop-after-init
uv run python odoo-bin -c odoo.conf -u <addon> --stop-after-init
```

To add `take_ownership` to an existing database, pass `--with-demo`. Without it the sample devices are not loaded, even on a database that has demo data, and a later `-u` does not add them (`odoo/modules/loading.py:213`, `docs/specs/take_ownership.md`):

```
uv run python odoo-bin -c odoo.conf -i take_ownership --with-demo --stop-after-init
```

## Test

- Test in a separate database so the shop's data stays as it is. The first run installs the addon; later runs use `-u <addon>` in place of `-i <addon>`. A failed test gives a non-zero exit code (`odoo/tools/config.py`, `odoo/service/server.py`).

```
uv run python odoo-bin -c odoo.conf -d ownership_test -i <addon> --with-demo --test-tags /<addon> --http-port 8070 --stop-after-init
```

- `--test-tags /<addon>:<TestClass>` runs one class (`odoo/tests/tag_selector.py`).
- Check the log for the line counting tests run: a test file not imported in the addon's test package is skipped silently (`.claude/skills/odoo-guidelines/guidelines/tests.md`).
- Browser tests (tours, Hoot) start a browser; see `docs/specs/web_client.md`.

Running the tests of Odoo's own modules has two known traps, seen with `addons/product/tests/` on this repo:

- `at_install` tests can fail with errors such as `name 'website' is not defined` or a not-null violation when the database has more modules installed than are loaded at that point (`addons/product/tests/test_product_pricelist.py:13`, `addons/website/models/ir_access.py:8`). Use a fresh database with only the module under test.
- `test_import_create_product_demo_xls` fails for `product.pricelist` on unchanged code (`addons/product/tests/test_import_files.py`).

Lint Python with the repo's ruff settings: `uvx ruff check addons/<addon>`. Run it on your addon only, because Odoo's own modules report many findings (`ruff.toml`).

## Mistakes from older Odoo versions

If you learned Odoo 16, 17 or 18, check each of these. "Silent" means no error stops you (`odoo/upgrade_code/`).

| Old habit | Do this here | Proof |
|---|---|---|
| An ACL CSV for `ir.model.access` and `ir.rule` records | One `ir.access` model, in `addons/<module>/security/ir.access.csv`; a row with no group restricts everyone and grants nothing | `odoo/addons/base/models/ir_access.py:131`, `odoo/orm/models.py:3603` |
| `t-esc`, `t-raw` in server QWeb (silent: value not rendered, only a log warning) | `t-out` | `odoo/addons/base/models/ir_qweb.py:1927` |
| Manifest version `17.0.1.0.0` (silent: not installable) | `20.0.x.y.z` or `x.y.z` | `odoo/modules/module.py:501` |
| `_sql_constraints` (silent: ignored) | `models.Constraint`, `models.Index`, `models.UniqueIndex` | `odoo/orm/model_classes.py:176` |
| `name_get`, `_name_search` (silent: never called) | `_compute_display_name`, `_search_display_name` | `odoo/orm/models.py:1521` |
| Font Awesome `fa fa-*` (silent: blank) | `<i class="oi" data-icon="person">` with ARIA attributes | `odoo/upgrade_code/19.5-00-material-symbols-icons.py` |
| `state.x`, `props.y` in Owl templates | `this.state.x`, `this.props.y` | `addons/web/static/lib/owl/owl.js:3733` |
| `useState`, `useRef` | `proxy` or `signal`, `signal.ref()` | `addons/web/static/src/core/checkbox/checkbox.js:3` |
| `static props`, `defaultProps` | `useProps` with types | `addons/web/static/src/owl2/owl3_compatibility_layer.js:47` |
| `useEffect(fn, deps)` (silent: deps ignored) | `useEffect(fn)` or `useOnChange(deps, fn)` | `.claude/skills/odoo-web-guidelines/guidelines/javascript.md` |
| QUnit tests (silent: never run) | Hoot, in `web.assets_unit_tests` | `addons/web/__manifest__.py:459` |
| `publicWidget` on the website | `Interaction` in the `public.interactions` registry | `addons/web/static/src/public/interaction_service.js:401` |
| Kanban `t-name="kanban-box"` | `<t t-name="card">` | `addons/web/static/src/views/card/card_arch_parser.js:50` |
| `<group expand="0" string="Group By">` in search views | A bare `<group>` | `odoo/addons/base/rng/common.rng:295` |
| `attrs`, `states` in views | `invisible="state == 'done'"` and the like | `odoo/addons/base/models/ir_ui_view.py:510` |
| `<tree>`, `view_mode="tree,form"` | `<list>`, `list,form` | `odoo/upgrade_code/17.5-01-tree-to-list.py` |
| `groups_id` on users, `category_id` on groups | `group_ids`, `privilege_id` | `odoo/addons/base/models/res_users.py:250`, `odoo/addons/base/models/res_groups.py:44` |
| `read_group(domain, fields, groupby)` | The name remains but now takes `(domain, groupby, aggregates)` and returns tuples; prefer `_read_group` in Python, `formatted_read_group` from the client | `odoo/orm/models.py:1932`, `addons/web/models/models.py:1022` |
| `check_access_rights`, `check_access_rule` | `check_access`, `has_access` | `odoo/orm/models.py:3443` |
| `odoo.osv.expression` | `from odoo.fields import Domain` | `.claude/skills/odoo-guidelines/guidelines/orm.md` |
| `self._cr`, `self._context` (silent: deprecated) | `self.env.cr`, `self.env.context` | `odoo/orm/models.py:5398` |
| `@route(type='json')` (silent: deprecated) | `type='jsonrpc'` | `odoo/http/routing_map.py:190` |
| `ir.cron` fields `numbercall`, `doall` | Drop them | `odoo/addons/base/models/ir_cron.py` |
| `SavepointCase` | `TransactionCase` or `BaseCommon` | `odoo/tests/common.py`, `odoo/addons/base/tests/common.py` |

## Documentation upkeep

- After adding or removing a module, regenerate `docs/specs/modules.md` with `uv run python docs/tools/gen_modules.py`.
- After editing these docs, run `uv run python docs/tools/check_paths.py`. It checks that cited paths and line numbers exist and that each claim cites one, not that the claim is true (`docs/tools/check_paths.py`).
