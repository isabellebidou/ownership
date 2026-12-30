# Web client and theming

Scope: the back office single-page app (Owl front end), its asset bundles, its SCSS theme, and its JavaScript tests, as shipped in `addons/web/__manifest__.py` and `odoo/addons/base/models/ir_asset.py`.

## Modules

- `addons/web/__manifest__.py`: the web client, all main bundles, depends only on `base`.
- `odoo/addons/base/models/ir_asset.py`: resolves bundles from manifests and `ir.asset` records; `odoo/addons/base/models/assetsbundle.py` compiles them.
- `addons/web_tour/static/src/tour_plugin.js`: tours. Hoot, the unit test framework, is in `addons/web/static/lib/hoot/hoot.js`.
- House rules for anything under an addon's static folder: `.claude/skills/odoo-web-guidelines/SKILL.md`.

## Boot

- `GET /odoo` (and `/web`) is served by `addons/web/controllers/home.py:50`, which renders the `web.webclient_bootstrap` template at `addons/web/views/webclient_templates.xml:277`.
- That template loads `web.assets_web` for scripts and `web.assets_web` or `web.assets_web_dark` for styles (`addons/web/views/webclient_templates.xml:301`).
- `addons/web/static/src/main.js` calls `startWebClient` from `addons/web/static/src/start.js`, which mounts the `WebClient` of `addons/web/static/src/webclient/webclient.js` through `mountComponent` (`addons/web/static/src/env.js:112`).
- The front end is Owl 3.0.0-alpha.50 (`addons/web/static/lib/owl/owl.js:1808`) with an Owl 2 compatibility layer (`addons/web/static/src/owl2/owl3_compatibility_layer.js`).
- Every JavaScript file in an addon's static source or test folder is an ES module without any annotation, unless it opts out with `@odoo-module ignore` (`odoo/tools/js_transpiler.py:702`); the loader is `addons/web/static/src/module_loader.js`.

## Services and registries

- Services are now mostly Owl plugins added to the `services` resource (`addons/web/static/src/core/services.js:7`), for example the ORM (`addons/web/static/src/core/orm_plugin.js:80`) and dialogs (`addons/web/static/src/core/dialog/dialog_plugin.js`).
- `useService(name)` still works (`addons/web/static/src/core/utils/hooks.js:157`), backed by the `services` registry that `addons/web/static/src/core/legacy_service_starter.js:31` starts.
- `registry.category(...).add(key, value, {sequence, force})` throws on a duplicate key unless `force` is set (`addons/web/static/src/core/registry.js:95`).
- Useful categories: `fields` (`addons/web/static/src/views/fields/badge/badge_field.js`), `views` (`addons/web/static/src/views/kanban/kanban_view.js`), `actions` (`addons/web/static/src/webclient/actions/client_actions.js`), `systray` (`addons/web/static/src/webclient/navbar/navbar.js:25`), `main_components` (`addons/web/static/src/webclient/loading_indicator/loading_indicator.js`).

## Views

- A view is an object in the `views` registry (type, ArchParser, Controller, Model, Renderer), as in `addons/web/static/src/views/kanban/kanban_view.js`; the list one is `addons/web/static/src/views/list/list_view.js`.
- To customise one view only, register a copy under a new key and set `js_class` on the arch root (`addons/web/static/src/views/view.js:358`).
- Kanban cards are written as `<t t-name="card">` inside `<templates>` (`addons/product/views/product_template_views.xml:144`).
- The kanban `<progressbar>` element is the column header bar, not the field widget (`addons/product/views/product_template_views.xml:142`).

## Field widgets

- Lookup order is `<js_class>.<widget>`, `<viewType>.<widget>`, then `<widget>`; a missing widget only logs a warning and falls back to the type default (`addons/web/static/src/views/fields/field.js:115`).
- `widget="badge"` accepts selection, many2one and char. Color comes from `decoration-success="..."` and similar, or from an integer field named in `options="{'color_field': 'color'}"`, which wins over decorations; an empty value renders nothing (`addons/web/static/src/views/fields/badge/badge_field.js`, `addons/web/static/src/views/fields/badge/badge_field.xml`).
- `widget="progressbar"` accepts integer and float. Without `options="{'max_value': 'field_name'}"` the maximum is 100 and a percent sign is shown; `decoration-*` colors the bar (`addons/web/static/src/views/fields/progress_bar/progress_bar_field.js`).
- The progress bar renders a text input when the field is editable, so set `readonly="1"` for display only (`addons/web/static/src/views/fields/progress_bar/progress_bar_field.xml`).

A new widget in your addon looks like this, modelled on `addons/web/static/src/views/fields/badge/badge_field.js`:

```js
import { Component, useProps } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

export class MyField extends Component {
    static template = "my_addon.MyField"; // template uses this.props
    props = useProps({ ...standardFieldProps });
}
registry.category("fields").add("my_widget", { component: MyField, supportedTypes: ["char"] });
```

## Extending from a custom addon

- Declare files in your manifest under `assets`, and depend on `web`; `web.assets_backend` is the back office bundle (`addons/web/__manifest__.py:46`).
- Directives: a plain path appends; also `prepend`, `before`, `after`, `replace`, `remove`, `include` (`odoo/addons/base/models/ir_asset.py:151`). `before`, `after` and `replace` take a target and a path.
- Addons apply in dependency order (`odoo/addons/base/models/ir_asset.py:278`); `ir.asset` records with sequence under 16 apply before manifests, others after (`odoo/addons/base/models/ir_asset.py:14`).
- Change an Owl template with a second XML template using `t-inherit="web.SomeName"` and `t-inherit-mode="extension"` (or `primary` for a copy), then `xpath` (`odoo/addons/base/models/assetsbundle.py:472`, `addons/web/static/src/core/template_inheritance.js`).
- Change behaviour with `patch()` (`addons/web/static/src/core/utils/patch.js:71`), but prefer a registry entry or subclass (`.claude/skills/odoo-web-guidelines/guidelines/javascript.md`).
- Main anchors: templates `web.NavBar`, `web.NavBar.AppsMenu`, `web.NavBar.SectionsMenu` (`addons/web/static/src/webclient/navbar/navbar.xml`); QWeb page `web.webclient_bootstrap` (`addons/web/views/webclient_templates.xml:277`).

## SCSS variables and load order

- Bundles are compiled as one SCSS stream. Theme variables use `!default`, so the first definition wins (`addons/web/static/src/scss/primary_variables.scss:104`).
- Order in `web.assets_backend`: Bootstrap functions and mixins, Odoo helpers, `addons/web/static/src/scss/primary_variables.scss`, every `addons/web/static/src/**/*.variables.scss`, `addons/web/static/src/scss/secondary_variables.scss`, Bootstrap overrides, Bootstrap, then components (`addons/web/__manifest__.py:374`, `addons/web/__manifest__.py:46`).
- Brand chain: `$o-community-color` feeds `$o-brand-odoo` and `$o-brand-primary`; `$o-brand-primary` feeds `$o-action`, links and primary buttons (`addons/web/static/src/scss/primary_variables.scss:108`).
- The navbar uses `$o-navbar-background`, which defaults to `$o-brand-odoo`; text is `$o-navbar-entry-color`, the counter badge `$o-navbar-badge-bg` (`addons/web/static/src/webclient/navbar/navbar.variables.scss:7`).
- Fonts: `$o-font-family-sans-serif`, `$o-headings-font-family`, `$o-font-family-monospace` (`addons/web/static/src/scss/primary_variables.scss:151`). Page background: `$o-webclient-background-color` (`addons/web/static/src/scss/secondary_variables.scss:1`).

## Theming the back office only

`addons/take_ownership/__manifest__.py` themes this repo's back office this way, with its files in `addons/take_ownership/static/src/scss`. The values are listed in [Take Ownership](take_ownership.md).

Put the variables in your addon and insert them into `web.assets_backend`, before the file that defines the defaults (`addons/web/__manifest__.py:367`). Do not use `web._assets_primary_variables`: it is also part of the website and report bundles (`addons/web/__manifest__.py:374`, `addons/web/__manifest__.py:244`).

This manifest fragment follows the directive format of `odoo/addons/base/models/ir_asset.py`:

```python
"assets": {
    "web.assets_backend": [
        ("before", "web/static/src/scss/primary_variables.scss",
                   "my_addon/static/src/scss/backend_variables.scss"),
        "my_addon/static/src/scss/fonts.scss",
    ],
},
```

The variables file overrides names from `addons/web/static/src/scss/primary_variables.scss`; the colors here are placeholders:

```scss
$o-brand-odoo: #073B4C;          // navbar background
$o-brand-primary: #06D6A0;       // buttons, $o-action
$o-main-link-color: #073B4C;
$o-navbar-background: #073B4C;
$o-font-family-sans-serif: ("My Font", sans-serif);
$o-headings-font-family: ("My Font", sans-serif);

// Primary button text is hard-coded white; override the whole "primary" entry.
$o-btns-bs-override: ("primary": (
    background: $o-brand-primary, border: $o-brand-primary, color: #073B4C,
    hover-background: darken($o-brand-primary, 8%), hover-border: darken($o-brand-primary, 8%),
    hover-color: #073B4C,
    active-background: mix($o-brand-primary, white, 30%), active-border: $o-brand-primary,
    active-color: #073B4C,
    disabled-background: $o-brand-primary, disabled-border: $o-brand-primary,
    disabled-color: #073B4C,
));
```

- The button map is merged one level deep, so a partial `primary` entry drops the other keys (`addons/web/static/src/scss/primary_variables.scss:271`, `addons/web/static/src/scss/bootstrap_review_backend.scss`).
- Ship font files in your addon and declare `@font-face` in an SCSS file; do not link a font service (`.claude/skills/odoo-web-guidelines/guidelines/assets.md`).
- The recipe covers only `web.assets_backend` and the bundles that include it. Separately compiled ones, such as `web.assets_backend_lazy` (graph, pivot), keep the default variables unless you add the same `before` directive to them (`addons/web/__manifest__.py:127`).
- The browser `theme-color` is hard-coded and needs a QWeb inherit of the bootstrap template (`addons/web/views/webclient_templates.xml:280`).
- The login page is not the back office: it uses the frontend bundle (`addons/web/__manifest__.py:159`).
- This project's brand values are in `.claude/skills/brand/SKILL.md`.
- The fragments above are illustrations; the working files are in `addons/take_ownership/static/src/scss`.

## Dark mode

- A dark bundle exists, `web.assets_web_dark`, which adds web's `addons/web/static/src/**/*.dark.scss` files (`addons/web/__manifest__.py:141`), but `color_scheme()` always returns `light` here (`addons/web/models/ir_http.py:78`) and `$enable-dark-mode` is false (`addons/web/static/src/scss/bootstrap_overridden.scss:72`).
- If your addon globs its whole source folder into `web.assets_backend`, remove its dark SCSS files there and add them to `web.assets_web_dark`, as web does (`addons/web/__manifest__.py`).

## Icons

- Use `<i class="oi" data-icon="apps"/>`, with Material Symbols names (`addons/web/static/src/webclient/navbar/navbar.xml`, `addons/web/icons.py`).
- Icon fonts and size classes come from the `web.icons_fonts` bundle (`addons/web/static/src/webclient/icons.scss`).
- Give each icon a label or `aria-hidden` (`.claude/skills/odoo-web-guidelines/guidelines/templates.md`).

## Access rights

- The client only hides things; security is server side. Web's own rows are in `addons/web/security/ir.access.csv`.
- `ir.asset` records are restricted to `base.group_system` (`odoo/addons/base/security/ir.access.csv:88`).

## Tests and tours

- Hoot files go in the addon's static tests folder, named with a .test.js suffix, and are declared in `web.assets_unit_tests` (`addons/product/__manifest__.py:78`). Example: `addons/web/static/tests/views/fields/badge_field.test.js`; also `addons/web/static/tests/views/fields/progress_bar_field.test.js`.
- Helpers such as `mountView`, `defineModels` and `onRpc` come from `addons/web/static/tests/web_test_helpers.js`. Run interactively at `/web/tests`.
- Python runs Hoot through `WebSuite` (desktop) and `MobileWebSuite` (`addons/web/tests/test_js.py:192`); a test calling `.only` or `.debug` is rejected (`addons/web/tests/test_js.py:12`).
- Tours go in the tours folder of the static tests, in the `web.assets_tests` bundle (`addons/web/__manifest__.py:412`), registered in `web_tour.tours` with a `steps` function (`addons/web/static/tests/tours/user_switch_tour.js`).
- A tour is run by `self.start_tour("/odoo", "my_tour", login="admin")` from an `HttpCase` tagged `post_install` (`odoo/tests/common.py:2996`).
- Browser tests are skipped, not failed, without Chrome or `websocket-client` (`odoo/tests/common.py`).

A module tag also selects the cross-module Hoot suites for that addon (`odoo/tests/tag_selector.py:113`). Use a throwaway database, not the one named in `odoo.conf`, and another port if 8069 is taken (`-u` instead of `-i` once installed; not run while writing this):

```
uv run python odoo-bin -c odoo.conf -d ownership_test -i my_addon --with-demo --test-tags /my_addon --http-port 8070 --stop-after-init
```

## Pitfalls compared with older Odoo

- `static props` and `defaultProps` throw; use `props = useProps({...})` with `t` types (`addons/web/static/src/owl2/owl3_compatibility_layer.js:47`).
- Templates reach component members through `this.`, as in `this.props` (`addons/web/static/src/views/fields/badge/badge_field.xml`).
- `useState` and `useRef` are gone; use `proxy` and `signal.ref()` (`.claude/skills/odoo-web-guidelines/guidelines/javascript.md`, `addons/web/static/src/views/fields/progress_bar/progress_bar_field.js`).
- Use `t-out`, since `t-esc` is deprecated (`addons/web/static/lib/owl/owl.js:5591`).
- `env.debug` and `env.isSmall` throw (`addons/web/static/src/env.js:16`).
- Write `<list>`, not `<tree>` (`odoo/addons/base/models/ir_ui_view.py:157`).
- Icons are `oi` with `data-icon`, not class-per-icon names (`addons/web/static/src/webclient/navbar/navbar.xml`).
- Add `?debug=assets` to the URL to rebuild bundles when files change (`odoo/addons/base/models/ir_qweb.py:2940`). Bundle file lists are cached, so restart and update the module after editing a manifest (`odoo/addons/base/models/ir_asset.py`).
