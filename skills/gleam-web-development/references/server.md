# Server with a database

Uses `app/web.gleam` from SKILL.md.

## Startup

```gleam
// src/app.gleam
import app/router
import app/web.{Context}
import envoy
import gleam/erlang/process
import gleam/otp/static_supervisor as supervisor
import mist
import pog
import wisp
import wisp/wisp_mist

pub fn main() -> Nil {
  wisp.configure_logger()

  // Signs cookies: at least 64 characters, and the same across restarts.
  let assert Ok(secret_key_base) = envoy.get("SECRET_KEY_BASE")
  let assert Ok(database_url) = envoy.get("DATABASE_URL")
  let assert Ok(priv) = wisp.priv_directory("app")

  let pool_name = process.new_name("database")
  let assert Ok(database) = pog.url_config(pool_name, database_url)
  let context =
    Context(
      db: pog.named_connection(pool_name),
      static_directory: priv <> "/static",
    )

  let server =
    router.handle_request(_, context)
    |> wisp_mist.handler(secret_key_base)
    |> mist.new
    |> mist.bind("0.0.0.0")
    |> mist.port(8000)

  let assert Ok(_) =
    supervisor.new(supervisor.RestForOne)
    |> supervisor.add(pog.supervised(database))
    |> supervisor.add(mist.supervised(server))
    |> supervisor.start

  process.sleep_forever()
}
```

## Routing

```gleam
// src/app/router.gleam
import app/person
import app/web.{type Context}
import gleam/http.{Get, Post}
import wisp.{type Request, type Response}

pub fn handle_request(request: Request, context: Context) -> Response {
  use request <- web.middleware(request, context)

  case wisp.path_segments(request), request.method {
    ["health"], Get -> wisp.ok()
    ["people"], Get -> person.list(context)
    ["people"], Post -> person.create(request, context)
    ["people"], _ -> wisp.method_not_allowed([Get, Post])
    _, _ -> wisp.not_found()
  }
}
```

## Handlers and queries

```gleam
// src/app/person.gleam
import app/web.{type Context}
import gleam/dynamic/decode
import gleam/json.{type Json}
import gleam/string
import pog
import wisp.{type Request, type Response}

pub type Person {
  Person(id: Int, name: String)
}

pub fn list(context: Context) -> Response {
  let result =
    pog.query("select id, name from people order by id")
    |> pog.returning(row_decoder())
    |> pog.execute(context.db)

  case result {
    Ok(returned) ->
      json.array(returned.rows, to_json)
      |> json.to_string
      |> wisp.json_response(200)
    Error(error) -> query_failed(error)
  }
}

pub fn create(request: Request, context: Context) -> Response {
  use body <- wisp.require_json(request)

  case decode.run(body, name_decoder()) {
    Error(_) -> wisp.unprocessable_content()
    Ok(name) -> insert(context, name)
  }
}

fn insert(context: Context, name: String) -> Response {
  let result =
    pog.query("insert into people (name) values ($1) returning id, name")
    |> pog.parameter(pog.text(name))
    |> pog.returning(row_decoder())
    |> pog.execute(context.db)

  case result {
    Ok(pog.Returned(rows: [person, ..], ..)) ->
      to_json(person) |> json.to_string |> wisp.json_response(201)
    Ok(_) -> wisp.internal_server_error()
    Error(pog.ConstraintViolated(constraint: "people_name_key", ..)) ->
      wisp.response(409)
    Error(error) -> query_failed(error)
  }
}

fn query_failed(error: pog.QueryError) -> Response {
  wisp.log_error("Query failed: " <> string.inspect(error))
  wisp.internal_server_error()
}

/// Rows are decoded by column position, not by name.
fn row_decoder() -> decode.Decoder(Person) {
  use id <- decode.field(0, decode.int)
  use name <- decode.field(1, decode.string)
  decode.success(Person(id:, name:))
}

fn name_decoder() -> decode.Decoder(String) {
  use name <- decode.field("name", decode.string)
  decode.success(name)
}

fn to_json(person: Person) -> Json {
  json.object([
    #("id", json.int(person.id)),
    #("name", json.string(person.name)),
  ])
}
```
