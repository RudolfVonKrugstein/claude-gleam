# Application

Loads a list over HTTP, shows it keyed, and handles Enter in an input.

```gleam
// src/app.gleam
import gleam/dynamic/decode
import gleam/list
import lustre
import lustre/attribute
import lustre/effect.{type Effect}
import lustre/element.{type Element}
import lustre/element/html
import lustre/element/keyed
import lustre/event
import rsvp

pub type Model {
  Model(items: List(Item), draft: String, error: Bool)
}

pub type Item {
  Item(id: String, name: String)
}

pub type Msg {
  ApiReturnedItems(Result(List(Item), rsvp.Error(String)))
  UserTypedDraft(String)
  UserPressedEnter
}

pub fn main() -> Nil {
  let app = lustre.application(init, update, view)
  let assert Ok(_) = lustre.start(app, "#app", Nil)
  Nil
}

pub fn init(_flags: Nil) -> #(Model, Effect(Msg)) {
  #(Model(items: [], draft: "", error: False), fetch_items())
}

pub fn update(model: Model, msg: Msg) -> #(Model, Effect(Msg)) {
  case msg {
    ApiReturnedItems(Ok(items)) -> #(
      Model(..model, items:, error: False),
      effect.none(),
    )
    ApiReturnedItems(Error(_)) -> #(Model(..model, error: True), effect.none())
    UserTypedDraft(draft) -> #(Model(..model, draft:), effect.none())
    UserPressedEnter -> {
      let item = Item(id: model.draft, name: model.draft)
      #(Model(..model, items: [item, ..model.items], draft: ""), effect.none())
    }
  }
}

fn fetch_items() -> Effect(Msg) {
  let item = {
    use id <- decode.field("id", decode.string)
    use name <- decode.field("name", decode.string)
    decode.success(Item(id:, name:))
  }
  rsvp.get("/api/items", rsvp.expect_json(decode.list(item), ApiReturnedItems))
}

pub fn view(model: Model) -> Element(Msg) {
  html.main([], [
    html.label([attribute.for("draft")], [html.text("New item")]),
    html.input([
      attribute.id("draft"),
      attribute.value(model.draft),
      event.on_input(UserTypedDraft),
      event.advanced("keydown", enter_decoder()),
    ]),
    case model.error {
      True -> html.p([attribute.role("alert")], [html.text("Loading failed")])
      False -> element.none()
    },
    keyed.ul(
      [],
      list.map(model.items, fn(item) {
        #(item.id, html.li([], [html.text(item.name)]))
      }),
    ),
  ])
}

/// A failing decoder means the event is ignored. The first argument of
/// `decode.failure` is only a placeholder of the right type.
fn enter_decoder() -> decode.Decoder(event.Handler(Msg)) {
  let handler =
    event.handler(
      dispatch: UserPressedEnter,
      prevent_default: True,
      stop_propagation: False,
    )
  use key <- decode.field("key", decode.string)
  case key {
    "Enter" -> decode.success(handler)
    _ -> decode.failure(handler, "Enter")
  }
}
```

## Tests

`route` is in effects-and-routing.md.

```gleam
// test/app/lustre_test.gleam
import app.{ApiReturnedItems, Item, Model, UserPressedEnter}
import app/route
import gleam/uri
import lustre/dev/query

pub fn enter_adds_the_draft_test() {
  let model = Model(items: [], draft: "Milk", error: False)
  let #(model, _) = app.update(model, UserPressedEnter)
  assert model == Model(items: [Item("Milk", "Milk")], draft: "", error: False)
}

pub fn items_are_shown_test() {
  let #(model, _) = app.init(Nil)
  let #(model, _) = app.update(model, ApiReturnedItems(Ok([Item("1", "Milk")])))
  let item = query.element(matching: query.tag("li"))
  let assert Ok(_) = query.find(in: app.view(model), matching: item)
}

pub fn route_test() {
  let assert Ok(uri) = uri.parse("https://example.com/posts/42")
  assert route.parse(uri) == route.Post("42")
}
```
