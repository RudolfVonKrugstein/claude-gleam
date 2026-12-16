# OTP examples

## Actor

The message type is hidden and functions are exposed.

```gleam
// src/app/counter.gleam
import gleam/erlang/process.{type Name, type Subject}
import gleam/otp/actor
import gleam/otp/supervision.{type ChildSpecification}

pub opaque type Message {
  Increment
  Get(reply_to: Subject(Int))
}

pub fn start(
  name: Name(Message),
) -> Result(actor.Started(Subject(Message)), actor.StartError) {
  actor.new(0)
  |> actor.named(name)
  |> actor.on_message(handle_message)
  |> actor.start
}

pub fn supervised(name: Name(Message)) -> ChildSpecification(Subject(Message)) {
  supervision.worker(fn() { start(name) })
}

pub fn increment(counter: Subject(Message)) -> Nil {
  process.send(counter, Increment)
}

pub fn get(counter: Subject(Message)) -> Int {
  process.call(counter, waiting: 1000, sending: Get)
}

fn handle_message(count: Int, message: Message) -> actor.Next(Int, Message) {
  case message {
    Increment -> actor.continue(count + 1)
    Get(reply_to:) -> {
      process.send(reply_to, count)
      actor.continue(count)
    }
  }
}
```

## Supervision tree

```gleam
// src/app/application.gleam
import app/counter
import gleam/erlang/process.{type Name}
import gleam/otp/actor
import gleam/otp/static_supervisor as supervisor

pub fn main() -> Nil {
  let counter_name = process.new_name("counter")
  let assert Ok(_) = start(counter_name)

  counter.increment(process.named_subject(counter_name))
  process.sleep_forever()
}

pub fn start(
  counter_name: Name(counter.Message),
) -> Result(actor.Started(supervisor.Supervisor), actor.StartError) {
  supervisor.new(supervisor.OneForOne)
  |> supervisor.restart_tolerance(intensity: 5, period: 10)
  |> supervisor.add(counter.supervised(counter_name))
  |> supervisor.start
}
```

## Children started on demand

```gleam
// src/app/job.gleam
import gleam/erlang/process.{type Name, type Subject}
import gleam/otp/actor
import gleam/otp/factory_supervisor as factory
import gleam/otp/supervision.{type ChildSpecification}

pub type JobMessage {
  Finish
}

pub type JobSupervisor =
  Name(factory.Message(String, Subject(JobMessage)))

pub fn supervised(
  name: JobSupervisor,
) -> ChildSpecification(factory.Supervisor(String, Subject(JobMessage))) {
  factory.worker_child(start_job)
  |> factory.named(name)
  |> factory.supervised
}

pub fn run(
  name: JobSupervisor,
  id: String,
) -> Result(actor.Started(Subject(JobMessage)), actor.StartError) {
  factory.start_child(factory.get_by_name(name), id)
}

fn start_job(
  id: String,
) -> Result(actor.Started(Subject(JobMessage)), actor.StartError) {
  actor.new(id)
  |> actor.on_message(fn(_id, message) {
    case message {
      Finish -> actor.stop()
    }
  })
  |> actor.start
}
```

## Concurrent one-off work

```gleam
// src/app/parallel.gleam
import gleam/erlang/process
import gleam/list

/// Runs `work` on each item in its own process, keeping the order.
/// The processes are linked, so a crash in one also crashes the caller.
pub fn map(items: List(a), timeout: Int, work: fn(a) -> b) -> List(b) {
  items
  |> list.map(fn(item) {
    let reply = process.new_subject()
    process.spawn(fn() { process.send(reply, work(item)) })
    reply
  })
  |> list.map(fn(reply) {
    let assert Ok(value) = process.receive(reply, within: timeout)
      as "parallel work timed out"
    value
  })
}
```

## Tests

```gleam
// test/app/otp_test.gleam
import app/application
import app/counter
import app/job
import app/parallel
import gleam/erlang/process
import gleam/otp/static_supervisor as supervisor

pub fn counter_test() {
  let assert Ok(started) = counter.start(process.new_name("counter"))
  counter.increment(started.data)
  counter.increment(started.data)
  assert counter.get(started.data) == 2
}

pub fn restart_test() {
  let name = process.new_name("counter")
  let assert Ok(_) = application.start(name)
  let assert Ok(pid) = process.named(name)

  process.kill(pid)
  process.sleep(50)

  let assert Ok(new_pid) = process.named(name)
  assert new_pid != pid
  assert counter.get(process.named_subject(name)) == 0
}

pub fn job_test() {
  let name = process.new_name("jobs")
  let assert Ok(_) =
    supervisor.new(supervisor.OneForOne)
    |> supervisor.add(job.supervised(name))
    |> supervisor.start
  let assert Ok(started) = job.run(name, "job-1")
  assert process.is_alive(started.pid)
}

pub fn parallel_map_test() {
  assert parallel.map([1, 2, 3], 1000, fn(x) { x * 2 }) == [2, 4, 6]
}
```
