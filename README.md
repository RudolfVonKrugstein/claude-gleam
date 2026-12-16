# Gleam plugin for Claude Code

Gleam and its main packages have changed a lot, and language models, smaller
ones especially, still write some of the old APIs. This plugin corrects that. It
is deliberately small: it covers what changed and what models get wrong, and has
Claude check everything else against the package source and the compiler.

It is based on the original [Gleam plugin](https://github.com/renatillas/gleam)
by Renata Amutio. Version 2 is a restructured and shortened version of it, with
the examples updated to current package versions.

## Contents

  | Skill                      | Covers                                                                               |
  | ---                        | ---                                                                                  |
  | `gleam-essentials`         | Looking up APIs, old-to-new tables, testing, conventions, CLI, publishing, deploying |
  | `gleam-otp-development`    | Actors, supervision, processes                                                       |
  | `gleam-web-development`    | Wisp, Mist, Pog                                                                      |
  | `gleam-lustre-development` | Lustre, rsvp, modem, dev tools                                                       |
  | `gleam-interop`            | Erlang, Elixir and JavaScript FFI                                                    |

Claude loads a skill when the task calls for it, and the longer examples in its
`references/` folder only when it needs them. You can also run one yourself,
for example `/gleam:gleam-essentials`.

The plugin also configures the Gleam language server, which needs `gleam` on
your `PATH`. Package lookups use `curl` and `jq` against hex.pm and
[gloogle.run](https://gloogle.run/) without an mcp server.

## Install

```claude
/plugin marketplace add RudolfVonKrugstein/claude-gleam
/plugin install gleam@gleam
```

To try a local checkout: `claude --plugin-dir .`

## Maintaining

Every Gleam example in the skills and their `references/` is compiled, with
warnings as errors, and its tests are run against the latest packages:

```sh
python3 scripts/check_snippets.py                        # all skills
python3 scripts/check_snippets.py gleam-otp-development  # one skill
```

CI does the same on every push and weekly, so a package release that breaks an
example shows up as a failed run. The old-to-new tables are not checked
automatically.

- A `gleam` block must be a complete module and start with its path:
  `// src/app/user.gleam`.
- A new skill needs an entry in `SKILLS` in the script, listing its packages.
- When you update a skill, update the versions at its top.
- For a release, raise the version in both files in `.claude-plugin/`.

MIT licensed, like the original.
