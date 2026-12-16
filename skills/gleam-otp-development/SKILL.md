---
name: gleam-otp-development
description: Actors, supervision trees and processes with gleam_otp and
  gleam_erlang 1.x. Use when writing or reviewing Gleam code that uses gleam/otp
  or gleam/erlang/process, background workers, or concurrency on the BEAM.
---

# Gleam OTP

Written against gleam_otp 1.3.0 and gleam_erlang 1.3.0. Both had breaking 1.0
rewrites, so most examples online and in memory are wrong. To check an API, see
the gleam-essentials skill.

## Old to new

  | Outdated or wrong                                 | Current                                                                                            |
  | ---                                               | ---                                                                                                |
  | `gleam/otp/supervisor`                            | `gleam/otp/static_supervisor` (fixed children), `gleam/otp/factory_supervisor` (started on demand) |
  | `gleam/otp/task`                                  | Removed. `process.spawn` and a reply `Subject`, see the examples                                   |
  | `actor.start(state, handler)`, `actor.start_spec` | `actor.new(state) \|> actor.on_message(handler) \|> actor.start`                                   |
  | Handler `fn(message, state)`                      | `fn(state, message)`                                                                               |
  | `actor.start` gives `Ok(subject)`                 | Gives `Ok(actor.Started(pid:, data:))`; the subject is `data`                                      |
  | `actor.Stop(process.Normal)`                      | `actor.stop()`, `actor.stop_abnormal(reason)`                                                      |
  | `process.call(subject, Message, 1000)`            | `process.call(subject, 1000, Message)`                                                             |
  | `process.start(fn, linked)`                       | `process.spawn` (linked), `process.spawn_unlinked`                                                 |
  | `process.named(name)` as a subject                | `process.named_subject(name)`; `named` looks up a `Pid`                                            |

[references/examples.md](references/examples.md) has complete modules: a named
actor, its supervision tree, children started on demand, a concurrent map, and
tests for them.

## Actors

Make the message type opaque and expose functions.

`process.call` crashes the caller on timeout or if the actor is down. Use
`actor.new_with_initialiser` when setup must run inside the actor process; its
callback returns `Ok(actor.initialised(state) |> actor.returning(data))`.

## Supervision tree

A restarted actor has a new pid, so a plain subject to it goes dead. Anything
that talks to a supervised actor should go through a **name**.

`process.new_name` makes a *different* name on every call, even with the same
prefix, and each one is an atom that is never freed. Create names once in `main`
and pass them down. Never create them in a loop, request handler or actor.

- `OneForOne` restarts the failed child, `OneForAll` restarts all of them, and
  `RestForOne` restarts it and those added after it (for children that depend on
  earlier ones).
- Default tolerance is 2 restarts in 5 seconds, after which the supervisor
  itself fails.
- `supervisor.supervised(builder)` turns a supervisor into a child of another.
- `supervision.restart(child, supervision.Transient)` restarts only after a
  crash; `Temporary` never does; the default is `Permanent`.
- The process that calls `start` is linked to the tree and must stay alive,
  hence `sleep_forever`.

## Processes

- Only the process that created a subject can receive from it.
- `process.spawn` links, so a crash in the new process also crashes the caller.
- Do not use a process to organise code or to hold configuration.
- Messages are copied between processes. Send an id rather than a large
  structure.
- An actor handles one message at a time. Do not `call` it once per item in a
  loop; send a batch. Slow work inside a handler blocks every caller.
- An actor that calls itself, or two that call each other, deadlock until the
  timeout.
