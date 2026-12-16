---
name: gleam-lustre-development
description: Frontend development in Gleam with Lustre 5. Use for single page
  apps, UI components, web components, effects, HTTP from the browser, routing,
  and lustre_dev_tools configuration.
---

# Lustre

Written against lustre 5.8.0, lustre_dev_tools 2.4.0, rsvp 2.0.0, modem 2.1.3.
To check an API, see the gleam-essentials skill.

## Old to new

  | Outdated or wrong                               | Current                                                                                                                           |
  | ---                                             | ---                                                                                                                               |
  | `element.keyed(html.ul(..), ..)`                | `keyed.ul(attributes, [#(key, element)])` from `lustre/element/keyed`                                                             |
  | `lustre_http`                                   | `rsvp`                                                                                                                            |
  | `rsvp.Error`                                    | `rsvp.Error(body)`, so `rsvp.Error(String)` with `expect_json`                                                                    |
  | `effect.from(fn(dispatch) { rsvp.get(..) })`    | `rsvp.get` already returns an `Effect`                                                                                            |
  | `event.on(name, fn(event) { .. })`              | `event.on(name, decoder)`                                                                                                         |
  | `event.prevent_default(event)` inside a handler | `event.advanced(name, decoder)` giving an `event.handler(..)`, or wrap the attribute: `event.prevent_default(event.on_click(..))` |
  | `component.on_context_change`                   | Deprecated. Return `effect.subscribe(key, decoder)` from `init`                                                                   |
  | `lustre.component(init, update, view, dict)`    | `lustre.component(init, update, view, options)` with options from `lustre/component`                                              |
  | `attribute.aria_pressed(True)`                  | Takes a `String`, as it can also be `"mixed"`. `aria_expanded` takes a `Bool`                                                     |

## Application

`lustre.element` is static, `lustre.simple` has no effects, `lustre.application`
has effects, and `lustre.component` can be registered as a custom element.
Complete examples:

- [references/app.md](references/app.md): application with HTTP, a keyed list, a
  keydown handler, and tests
- [references/effects-and-routing.md](references/effects-and-routing.md): a
  custom effect with FFI, and routing with modem
- [references/web-component.md](references/web-component.md): attributes,
  properties, events and slots

In an event decoder, `decode.failure(placeholder, "Enter")` means the event is
ignored.

## Conventions

**Messages say what happened, not what to do**, as subject, verb, object:
`UserClickedSave`, `ApiReturnedUsers(Result(..))`, `ParentSetValue(String)`,
`TimerFired`. Not `Save`, `SetValue` or `LoadUsers`.

- Use `lustre/element/keyed` for any list that can be reordered, filtered or
  added to. Keys must be unique and stable, so not the index.
- Prefer view functions over components:
  `fn button(attributes, children) -> Element(msg)`. Take a list of attributes
  so callers can extend it.
- Only make a web component when it needs its own private state. Do not nest
  update loops just to organise code.
- For a page or section with its own `Msg`, wrap it with
  `element.map(view, SettingsMsg)` and `effect.map(effects, SettingsMsg)`.
- All side effects go through `Effect`. Never touch the DOM or call FFI in
  `update` or `view`. To run after the view is in the DOM, use
  `effect.before_paint` or `effect.after_paint`.

## Web components

- Call `lustre.register` once in `main`, before `lustre.start`.
- Attributes are strings. Use a property for anything else.
- `component.set_pseudo_state("open")` is an effect, and lets CSS match
  `:state(open)`.
- Share data with nested components using `effect.provide(key, json)` and
  `effect.subscribe(key, decoder)`.

## Testing

`update` and `view` are plain functions. `lustre/dev/query` finds elements and
`lustre/dev/simulate` runs a whole app without a browser.

## Dev tools

```sh
gleam add --dev lustre_dev_tools
gleam run -m lustre/dev start          # dev server with live reload
gleam run -m lustre/dev build          # bundle to ./dist
```

Set `target = "javascript"` in gleam.toml.

```toml
[tools.lustre.build]
minify = true
outdir = "./dist"

[tools.lustre.dev]
port = 1234

# The `from` prefix is REMOVED: /api/users goes to localhost:3000/api/users
# only because `to` repeats it.
[[tools.lustre.dev.proxy]]
from = "/api"
to = "http://localhost:3000/api"
```

Tailwind 4 needs no config file: create `src/<project name>.css` containing
`@import "tailwindcss";`.
