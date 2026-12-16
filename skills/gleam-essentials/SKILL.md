---
name: gleam-essentials
description: What changed in Gleam and what models get wrong, plus how to look
  up real package APIs. Use whenever writing, reviewing, testing, building,
  publishing or deploying Gleam code (.gleam files, gleam.toml), and before
  adding or using any Gleam package.
---

# Gleam essentials

Written against Gleam 1.19.2, gleam_stdlib 1.3.2, gleeunit 1.11.0 (December
2026).

**Your memory of Gleam APIs may be out of date.** Look up a signature before
using it, and run `gleam build` after editing. If the compiler or the package
source disagrees with this file, they are right.

- **If you suspect a function or type could already exist, look it up on
  [gloogle.run](https://gloogle.run/)** before writing your own.
- **When writing tests, consider adding property tests with `qcheck`.** See
  Testing.

## Looking up an API

**Does it already exist?** Gloogle searches functions and types across all Gleam
packages, by name, by keyword or by type signature:

```sh
curl -sSL -G https://api.gloogle.run/search \
  --data-urlencode 'q=fn(List(a), fn(a) -> Bool) -> Bool' |
  jq -r '[.[] | arrays[]][] | [.package_name, .module_name + "." + .type_name, .version,
    (.documentation | split("\n")[0])] | @tsv' |
  awk -F'\t' '!seen[$1 $2]++' | head -20
```

Check gleam_stdlib and packages the project already has first. A small function
is rarely worth a new dependency. This API is undocumented: if it stops working,
use `https://gloogle.run/search?q=...` in a browser, or search Hex as below.

**Installed package:** read its source. It is exactly the locked version.

```sh
grep -n '^pub ' build/packages/wisp/src/wisp.gleam           # list the API
grep -n -B20 -A8 '^pub fn serve_static' build/packages/wisp/src/wisp.gleam
```

Stay in the project root. If the shell is inside `build/packages/`, `gleam test`
says "No tests found!" or builds that package instead.

**Find a package** (`build_tool:gleam` leaves out Elixir and Erlang packages):

```sh
curl -sSL 'https://hex.pm/api/packages?search=build_tool:gleam%20postgres&sort=recent_downloads' |
  jq -r '.[:10][] | [.name, .latest_stable_version, .meta.description] | @tsv'
```

**Latest version and retired (broken or insecure) releases:**

```sh
curl -sSL https://hex.pm/api/packages/wisp | jq '{latest_stable_version, retirements}'
```

**Read a package without installing it:**

```sh
dir=$(mktemp -d)
curl -sSL https://repo.hex.pm/tarballs/pog-4.1.0.tar | tar -xOf - contents.tar.gz | tar -xzf - -C "$dir"
grep -n '^pub ' "$dir/src/pog.gleam"
```

## Old to new

### Language

  | Outdated or wrong                                | Current                                                                               |
  | ---                                              | ---                                                                                   |
  | `io.debug(x)`                                    | `echo x`, or `echo x as "label"`. Remove before committing                            |
  | `should.equal(a, b)`, `let assert True = a == b` | `assert a == b`                                                                       |
  | `let assert expected = f()`                      | Checks nothing, it binds a new variable. `assert f() == expected`                     |
  | `a \|> b(c)` meaning `b(c)(a)`                   | Deprecated. `a \|> b(c)()`. Without the extra `()` it means `b(a, c)`                 |
  | `@target(erlang)`                                | Deprecated, though the compiler does not warn. `@external` with a Gleam fallback body |

### gleam_stdlib

  | Removed                                                                     | Current                                                                               |
  | ---                                                                         | ---                                                                                   |
  | `dynamic.field`, `dynamic.decode2`, `dynamic.from`, `dynamic.unsafe_coerce` | `gleam/dynamic/decode`; build values with `dynamic.string`, `dynamic.int`, ...        |
  | `result.then`                                                               | `result.try`                                                                          |
  | `list.range(1, n)`                                                          | `int.range(from:, to:, with:, run:)`, a fold that **excludes** `to`; or `list.repeat` |
  | `gleam/string_builder`, `gleam/bytes_builder`                               | `gleam/string_tree`, `gleam/bytes_tree`                                               |
  | `gleam/iterator`, `gleam/regex`                                             | Packages `gleam_yielder`, `gleam_regexp`                                              |
  | `list.at`                                                                   | Pattern match, or use a `dict`                                                        |

### Other packages

  | Outdated                                                         | Current                                                                           |
  | ---                                                              | ---                                                                               |
  | `json.decode(text, decoder)`                                     | `json.parse(from: text, using: decoder)`                                          |
  | `atom.create_from_string`                                        | `atom.create`                                                                     |
  | `gleam/otp/supervisor`, `gleam/otp/task`                         | See the gleam-otp-development skill                                               |
  | `wisp/testing`, `pog.connect`                                    | See the gleam-web-development skill                                               |
  | `element.keyed`, `lustre_http`, `rsvp.Error` without a parameter | See the gleam-lustre-development skill                                            |
  | `gleam_pgo`                                                      | `pog`                                                                             |
  | qcheck properties that return a `Bool`                           | Return `Nil`: use `assert` in the property. After a final `let assert`, add `Nil` |
  | `qcheck.int_uniform`, `qcheck.string_non_empty`                  | `qcheck.uniform_int`, `qcheck.non_empty_string`                                   |
  | `qcheck.map2(f, a, b)`                                           | `qcheck.map2(a, b, f)`                                                            |

### Command line

`gleam build --warnings-as-errors`, `gleam hex authenticate`, `gleam publish`,
`gleam remove <package>`, `gleam new --template erlang|javascript`. `gleam test`
has no watch mode. Review birdie snapshots with `gleam run -m birdie`.

`gleam new` already adds gleam_stdlib and gleeunit, and creates `.git`,
`.gitignore` and a GitHub workflow. Copy current CI versions from there.
`[dev-dependencies]` is now `[dev_dependencies]`.

## Testing

gleeunit runs public functions in `test/` whose names end in `_test`. Anything
else is silently skipped. Use `assert` to compare, and `let assert` only to
unwrap a value the rest of the test needs.

Consider a property test (`gleam add --dev qcheck`) when something should hold
for every input: round trips, parsers, sorting, arithmetic, or two
implementations that must agree. Keep a few example tests too. For snapshot
tests use `birdie`.

[references/json-and-tests.md](references/json-and-tests.md) has a JSON decoder
and encoder with example and property tests.

## Conventions

- Import modules qualified (`list.map`). Only types and constructors are
  imported unqualified.
- Fallible functions return `Result`, with `Nil` as the error if there is
  nothing to say. `Option` is for data that may be absent.
- Libraries never `panic` or `let assert`. Applications may, at startup.
- Module names are singular. Conversions are named `x_to_y`, or just `to_y`
  inside module `x`. Acronyms are words: `Json`, `parse_json`.
- Keep related code in one module. Do not split into `user/create.gleam`,
  `user/delete.gleam`.
- Everything lives under your package name (`src/my_package/...`). Internal
  modules go in `src/my_package/internal/`.

## Publishing

`gleam publish` needs `description` and `licences` in gleam.toml and a README
that is not the template. Publishing is public and hard to undo, so ask the user
first. Dependency ranges should span a major version: `">= 1.0.0 and < 2.0.0"`.

## Deploying

`gleam export erlang-shipment` writes a self-contained `build/erlang-shipment`
that needs only Erlang to run. Build and run on the same OTP major version, so
copy the compiler into the Erlang image you deploy on:

```dockerfile
FROM erlang:29-alpine AS build
COPY --from=ghcr.io/gleam-lang/gleam:v1.19.2-scratch /bin/gleam /bin/gleam
COPY . /app
WORKDIR /app
RUN gleam export erlang-shipment

FROM erlang:29-alpine
RUN adduser -D app
USER app
COPY --from=build /app/build/erlang-shipment /app
WORKDIR /app
ENTRYPOINT ["/app/entrypoint.sh"]
CMD ["run"]
```

Servers in containers must listen on `0.0.0.0`; mist defaults to localhost. Put
`build/` in `.dockerignore`.
