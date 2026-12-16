# JSON and tests

A decoder and encoder:

```gleam
// src/app/user.gleam
import gleam/dynamic/decode
import gleam/json

pub type User {
  User(name: String, age: Int)
}

pub fn decoder() -> decode.Decoder(User) {
  use name <- decode.field("name", decode.string)
  use age <- decode.optional_field("age", 0, decode.int)
  decode.success(User(name:, age:))
}

pub fn from_json(text: String) -> Result(User, json.DecodeError) {
  json.parse(from: text, using: decoder())
}

pub fn to_json(user: User) -> json.Json {
  json.object([
    #("name", json.string(user.name)),
    #("age", json.int(user.age)),
  ])
}
```

Example tests:

```gleam
// test/app/user_test.gleam
import app/user.{User}
import gleam/json

pub fn round_trip_test() {
  let joe = User(name: "Joe", age: 40)
  let text = joe |> user.to_json |> json.to_string
  assert user.from_json(text) == Ok(joe)
}

pub fn age_defaults_to_zero_test() {
  let assert Ok(joe) = user.from_json("{\"name\": \"Joe\"}")
  assert joe.age == 0
}

pub fn name_is_required_test() {
  let assert Error(_) = user.from_json("{}")
}
```

A property test:

```gleam
// test/app/user_property_test.gleam
import app/user.{User}
import gleam/json
import qcheck

pub fn round_trip_property_test() {
  let users =
    qcheck.map2(qcheck.string(), qcheck.uniform_int(), fn(name, age) {
      User(name:, age:)
    })
  use original <- qcheck.given(users)
  let text = original |> user.to_json |> json.to_string
  assert user.from_json(text) == Ok(original)
}
```
