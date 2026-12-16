# Forms, sessions, downloads

```gleam
// src/app/session.gleam
import gleam/bytes_tree
import gleam/list
import wisp.{type Request, type Response}

const cookie = "session"

const one_week = 604_800

pub fn log_in(request: Request) -> Response {
  use form <- wisp.require_form(request)

  case list.key_find(form.values, "name") {
    Ok(name) ->
      wisp.redirect(to: "/")
      |> wisp.set_cookie(request, cookie, name, wisp.Signed, one_week)
    Error(_) -> wisp.bad_request("Missing name")
  }
}

pub fn greet(request: Request) -> Response {
  case wisp.get_cookie(request, cookie, wisp.Signed) {
    Ok(name) -> wisp.html_response("Hello, " <> wisp.escape_html(name), 200)
    Error(_) -> wisp.redirect(to: "/login")
  }
}

pub fn log_out(request: Request) -> Response {
  wisp.redirect(to: "/")
  |> wisp.set_cookie(request, cookie, "", wisp.Signed, 0)
}

pub fn export() -> Response {
  wisp.ok()
  |> wisp.set_header("content-type", "text/csv")
  |> wisp.file_download_from_memory(
    named: "people.csv",
    containing: bytes_tree.from_string("name\nJoe\n"),
  )
}
```
