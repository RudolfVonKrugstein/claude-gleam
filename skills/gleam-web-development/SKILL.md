---
name: gleam-web-development
description: Backend web development in Gleam with Wisp 2, Mist and Pog
  (Postgres). Use for HTTP servers, REST APIs, routing, middleware, cookies,
  database queries and handler tests. For browser UI use
  gleam-lustre-development instead.
---

# Gleam web backend

Written against wisp 2.2.2, mist 6.0.3, pog 4.1.0, gleam_json 3.1.0. To check an
API, see the gleam-essentials skill.

**Require wisp 2.2.1 or later.** 2.1.1 and 2.2.0 are retired because
`serve_static` allowed path traversal.

## Old to new

  | Outdated or wrong                                       | Current                                                                             |
  | ---                                                     | ---                                                                                 |
  | `wisp/testing`                                          | `wisp/simulate`                                                                     |
  | `testing.post_json(path, headers, json)`                | `simulate.request(Post, path) \|> simulate.json_body(json)`                         |
  | `testing.string_body(response)`                         | `simulate.read_body(response)`                                                      |
  | Passing `Json` to `wisp.json_body` or `json_response`   | They take a `String`: `json.to_string` first                                        |
  | `StringTree` bodies in `html_response`, `json_response` | `String`                                                                            |
  | `wisp.unprocessable_entity()`                           | `wisp.unprocessable_content()`                                                      |
  | `wisp.entity_too_large()`                               | `wisp.content_too_large()`                                                          |
  | `wisp.bad_request()`                                    | `wisp.bad_request(detail)`. The detail is sent to the client                        |
  | `wisp.read_body_to_bitstring`                           | `wisp.read_body_bits`                                                               |
  | `pgo.execute(sql, db, params, decoder)`                 | `pog.query(sql) \|> pog.parameter(..) \|> pog.returning(..) \|> pog.execute(db)`    |
  | `pog.default_config()`, `pog.url_config(url)`           | Both take the pool name first: `pog.url_config(name, url)`                          |
  | `pog.connect(config)`                                   | `pog.supervised(config)` in the supervision tree, then `pog.named_connection(name)` |
  | `mist.start_http`                                       | `mist.start`, or `mist.supervised`                                                  |

pog has a dependency that is compiled with Elixir's `mix` if that is installed.
If the first build hangs, `mix` is asking to install Hex: run
`gleam build < /dev/null`.

## Layout

`app.gleam` starts the supervision tree, `app/web.gleam` holds the context and
middleware, `app/router.gleam` routes, and each resource has one module such as
`app/person.gleam`. Complete examples:

- [references/server.md](references/server.md): startup with mist and pog,
  routing, JSON handlers and queries
- [references/sessions.md](references/sessions.md): forms, signed cookies,
  file downloads
- [references/testing.md](references/testing.md): handler tests with
  `wisp/simulate`

## Startup

- Read `SECRET_KEY_BASE` from the environment. It signs cookies, so it needs at
  least 64 characters and must stay the same across restarts. Do not generate it
  with `wisp.random_string` at startup.
- Supervise the pool and mist with `RestForOne`, the pool first.
- `mist.bind("0.0.0.0")` is needed in containers; the default is localhost.

## Context and middleware

```gleam
// src/app/web.gleam
import pog
import wisp.{type Request, type Response}

pub type Context {
  Context(db: pog.Connection, static_directory: String)
}

pub fn middleware(
  request: Request,
  context: Context,
  next: fn(Request) -> Response,
) -> Response {
  let request = wisp.method_override(request)
  use <- wisp.log_request(request)
  use <- wisp.rescue_crashes
  use request <- wisp.handle_head(request)
  use request <- wisp.csrf_known_header_protection(request)
  use <- wisp.serve_static(
    request,
    under: "/static",
    from: context.static_directory,
  )
  next(request)
}
```

`csrf_known_header_protection` rejects requests from other origins. Leave it off
routes that other sites are meant to call. GET handlers must not change
anything.

## Queries

Rows are decoded by column position: `decode.field(0, decode.int)`. Always pass
values with `pog.parameter`, never by joining them into the SQL. `squirrel`
generates typed query functions from `.sql` files and `cigogne` runs migrations.
For SQLite use `sqlight`.

## Forms and cookies

- `Signed` cookies cannot be altered but can be read. Do not store secrets in
  them.
- Uploads are in `form.files`. `file.path` is a temporary file, deleted after
  the request, so move it to keep it. Never trust `file.file_name`.
- Query parameters: `wisp.get_query(request)` gives `List(#(String, String))`.
- Escape all user input in HTML with `wisp.escape_html`, or render with
  `lustre/element`, which escapes for you.

## Testing

Handlers are plain functions, so no server is needed. Routes that run no query
can be tested with an unconnected `pog.named_connection`.
`simulate.session(next_request, request, response)` carries cookies over to the
next request.
