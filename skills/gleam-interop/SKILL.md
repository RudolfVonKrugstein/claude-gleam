---
name: gleam-interop
description: Calling Erlang, Elixir or JavaScript from Gleam (and back) with
  @external. Use when writing FFI files (.erl, .mjs), wrapping an existing
  library or browser API, or constructing Gleam values such as Result, List or
  Option in foreign code.
---

# Gleam interop

Written against Gleam 1.19.2, gleam_erlang 1.3.0, gleam_javascript 1.0.1.

**Look for a package first** (see gleam-essentials). The compiler trusts
`@external` types without checking them, so a wrong one fails far from the
mistake. Keep externals private, wrap them in a typed function, and test them.

## Old to new

  | Outdated or wrong                                      | Current                                                                                                              |
  | ---                                                    | ---                                                                                                                  |
  | `new Ok(x)`, `new Error(x)`, `new NonEmpty(..)` in FFI | `Result$Ok(x)`, `Result$Error(x)`, `List$NonEmpty(first, rest)`                                                      |
  | `user["User$LoggedIn$0"]`                              | Accessors are functions: `User$LoggedIn$0(user)`, `User$LoggedIn$name(user)`                                         |
  | `import { Some } from "./gleam.mjs"`                   | `Option$Some` from `gleam_stdlib/gleam/option.mjs`                                                                   |
  | `atom.create_from_string`                              | `atom.create`                                                                                                        |
  | `dynamic.from("sha256")` for an atom argument          | A type with the variant `Sha256`, which is the atom `sha256`, or `atom.create("sha256")`; a Gleam string is a binary |

## JavaScript

Complete example: [references/javascript.md](references/javascript.md).

Prefer functions from the generated modules over touching the objects directly.
For a type `User`:

  | Function                                            | Use               |
  | ---                                                 | ---               |
  | `User$LoggedIn(id, name)`                           | Construct         |
  | `User$isLoggedIn(value)`                            | Check the variant |
  | `User$LoggedIn$0(value)`, `User$LoggedIn$id(value)` | Read a field      |

**Import paths are relative to the compiled file.** `src/` becomes
`build/dev/javascript/<package>/`, which also holds `gleam.mjs`, with
dependencies next to it. So from `src/x_ffi.mjs` it is `./gleam.mjs` and
`../gleam_stdlib/...`; from `src/app/x_ffi.mjs`, one more `../` on each.

- Gleam lists are not arrays. Iterate them with `for (const x of list)` or
  `list.toArray()`.
- Async functions return `Promise(a)` from `gleam/javascript/promise`. A
  rejected promise is not a `Result`: catch it in the FFI file.
- `Int` and `Float` are both `number`, `Nil` is `undefined`, and tuples are
  arrays.
- Recursion uses the JavaScript stack unless it is a direct tail call to the
  same function.

## Erlang and Elixir

Complete example: [references/erlang.md](references/erlang.md).

  | Gleam                | Erlang                                              |
  | ---                  | ---                                                 |
  | `String`, `BitArray` | Binary. Not a charlist: see `gleam/erlang/charlist` |
  | `Ok(x)`, `Error(x)`  | `{ok, X}`, `{error, X}`                             |
  | `Nil`, `True`        | `nil`, `true`                                       |
  | `LoggedIn(1, "Joe")` | `{logged_in, 1, <<"Joe">>}`                         |
  | `Guest` (no fields)  | `guest`                                             |
  | Module `app/user`    | `app@user`                                          |

- Use an external directly only if it returns exactly the Gleam shape. Many
  Erlang functions return `ok`, `undefined` or a 3-tuple, or raise: translate
  those in an `.erl` file, with `try ... catch` for exceptions.
- Erlang modules share one global namespace. Prefix yours with the package name.
- Elixir modules are `@external(erlang, "Elixir.String", "upcase")`. Macros
  cannot be called; wrap them in an Elixir function.
- Never make atoms from user input. They are never freed.

## Both targets

Every public function must have an implementation for the target being compiled,
even if it is never called. Give one external per target, or a Gleam body as the
fallback. Otherwise set `target` in gleam.toml and support only that one.

```gleam
// src/app/both.gleam
import gleam/list

@external(erlang, "lists", "reverse")
pub fn reverse(items: List(a)) -> List(a) {
  list.fold(items, [], list.prepend)
}
```

Test with `gleam test --target erlang` and `gleam test --target javascript`.
