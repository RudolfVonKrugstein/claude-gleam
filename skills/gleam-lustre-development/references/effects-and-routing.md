# Effects and routing

## Custom effect

```gleam
// src/app/clock.gleam
import lustre/effect.{type Effect}

pub fn after(milliseconds: Int, msg: msg) -> Effect(msg) {
  use dispatch <- effect.from
  set_timeout(milliseconds, fn() { dispatch(msg) })
}

@external(javascript, "./clock_ffi.mjs", "set_timeout")
fn set_timeout(_milliseconds: Int, _callback: fn() -> Nil) -> Nil {
  Nil
}
```

```javascript
// src/app/clock_ffi.mjs
export function set_timeout(milliseconds, callback) {
  globalThis.setTimeout(callback, milliseconds);
}
```

## Routing with modem

```gleam
// src/app/route.gleam
import gleam/uri.{type Uri}
import lustre/attribute.{type Attribute}
import lustre/effect.{type Effect}
import modem

pub type Route {
  Home
  Post(id: String)
  NotFound
}

pub fn parse(uri: Uri) -> Route {
  case uri.path_segments(uri.path) {
    [] -> Home
    ["posts", id] -> Post(id)
    _ -> NotFound
  }
}

pub fn href(route: Route) -> Attribute(msg) {
  attribute.href(case route {
    Home -> "/"
    Post(id) -> "/posts/" <> id
    NotFound -> "/404"
  })
}

/// For the model in `init`.
pub fn initial() -> Route {
  case modem.initial_uri() {
    Ok(uri) -> parse(uri)
    Error(_) -> Home
  }
}

/// Return from `init`. Links are then handled without a page load.
pub fn listen(to_msg: fn(Route) -> msg) -> Effect(msg) {
  modem.init(fn(uri) { to_msg(parse(uri)) })
}
```
