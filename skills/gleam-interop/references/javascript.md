# JavaScript FFI

Returns a `Result`, an `Option` and a `List`, and reads a custom type.

```gleam
// src/app/browser.gleam
import gleam/option.{type Option}

pub type User {
  Guest
  LoggedIn(id: Int, name: String)
}

@external(javascript, "./browser_ffi.mjs", "parse_number")
pub fn parse_number(text: String) -> Result(Float, String)

@external(javascript, "./browser_ffi.mjs", "user_name")
pub fn user_name(user: User) -> Option(String)

@external(javascript, "./browser_ffi.mjs", "characters")
pub fn characters(text: String) -> List(String)
```

```javascript
// src/app/browser_ffi.mjs
import {
  List$Empty,
  List$NonEmpty,
  Result$Error,
  Result$Ok,
} from "../gleam.mjs";
import { Option$None, Option$Some } from "../../gleam_stdlib/gleam/option.mjs";
import { User$LoggedIn$name, User$isLoggedIn } from "./browser.mjs";

export function parse_number(text) {
  try {
    return Result$Ok(Number(JSON.parse(text)));
  } catch (error) {
    return Result$Error(error.message);
  }
}

export function user_name(user) {
  return User$isLoggedIn(user)
    ? Option$Some(User$LoggedIn$name(user))
    : Option$None();
}

export function characters(text) {
  return [...text].reduceRight(
    (rest, first) => List$NonEmpty(first, rest),
    List$Empty(),
  );
}
```

```gleam
// test/app/browser_test.gleam
import app/browser.{Guest, LoggedIn}
import gleam/option.{None, Some}

pub fn parse_number_test() {
  assert browser.parse_number("1.5") == Ok(1.5)
  let assert Error(_) = browser.parse_number("nope")
}

pub fn user_name_test() {
  assert browser.user_name(LoggedIn(id: 1, name: "Joe")) == Some("Joe")
  assert browser.user_name(Guest) == None
}

pub fn characters_test() {
  assert browser.characters("abc") == ["a", "b", "c"]
}
```
