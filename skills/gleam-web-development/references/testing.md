# Handler tests

These test the modules in server.md and sessions.md.

```gleam
// test/app/web_test.gleam
import app/person
import app/router
import app/session
import app/web.{type Context, Context}
import gleam/erlang/process
import gleam/http.{Delete, Get, Post}
import gleam/json
import pog
import wisp
import wisp/simulate

/// Not connected to anything. Fine for routes that run no query.
fn context() -> Context {
  let db = pog.named_connection(process.new_name("test_database"))
  Context(db:, static_directory: "priv/static")
}

pub fn health_test() {
  let response =
    simulate.request(Get, "/health") |> router.handle_request(context())
  assert response.status == 200
}

pub fn wrong_method_test() {
  let response =
    simulate.request(Delete, "/people") |> router.handle_request(context())
  assert response.status == 405
}

pub fn invalid_json_test() {
  let response =
    simulate.request(Post, "/people")
    |> simulate.json_body(json.object([#("nope", json.int(1))]))
    |> person.create(context())
  assert response.status == 422
}

pub fn session_test() {
  let login =
    simulate.request(Post, "/login")
    |> simulate.form_body([#("name", "<Joe>")])
  let response = session.log_in(login)
  assert response.status == 303

  // `session` carries the cookies over to the next request.
  let response =
    simulate.request(Get, "/")
    |> simulate.session(login, response)
    |> session.greet
  assert simulate.read_body(response) == "Hello, &lt;Joe&gt;"
}

pub fn tampered_cookie_test() {
  let response =
    simulate.request(Get, "/")
    |> simulate.cookie("session", "Joe", wisp.PlainText)
    |> session.greet
  assert response.status == 303
}
```
