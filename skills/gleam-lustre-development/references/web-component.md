# Web component

Takes an attribute and a property, emits an event, and has a slot.

```gleam
// src/app/disclosure.gleam
import gleam/dynamic/decode
import gleam/json
import lustre
import lustre/attribute.{type Attribute}
import lustre/component
import lustre/effect.{type Effect}
import lustre/element.{type Element}
import lustre/element/html
import lustre/event

const tag = "app-disclosure"

/// Call once in `main`, before `lustre.start`.
pub fn register() -> Result(Nil, lustre.Error) {
  lustre.component(init, update, view, [
    component.on_attribute_change("label", fn(label) {
      Ok(ParentSetLabel(label))
    }),
    component.on_property_change("open", decode.map(decode.bool, ParentSetOpen)),
  ])
  |> lustre.register(tag)
}

// What the parent uses:

pub fn view_disclosure(
  attributes: List(Attribute(msg)),
  children: List(Element(msg)),
) -> Element(msg) {
  element.element(tag, attributes, children)
}

pub fn label(text: String) -> Attribute(msg) {
  attribute.attribute("label", text)
}

pub fn open(is_open: Bool) -> Attribute(msg) {
  attribute.property("open", json.bool(is_open))
}

pub fn on_toggle(to_msg: fn(Bool) -> msg) -> Attribute(msg) {
  event.on("toggle-open", {
    use is_open <- decode.field("detail", decode.bool)
    decode.success(to_msg(is_open))
  })
}

// Internals:

type Model {
  Model(label: String, open: Bool)
}

type Msg {
  ParentSetLabel(String)
  ParentSetOpen(Bool)
  UserClickedToggle
}

fn init(_: Nil) -> #(Model, Effect(Msg)) {
  #(Model(label: "", open: False), effect.none())
}

fn update(model: Model, msg: Msg) -> #(Model, Effect(Msg)) {
  case msg {
    ParentSetLabel(label) -> #(Model(..model, label:), effect.none())
    ParentSetOpen(open) -> #(Model(..model, open:), effect.none())
    UserClickedToggle -> {
      let open = !model.open
      #(Model(..model, open:), event.emit("toggle-open", json.bool(open)))
    }
  }
}

fn view(model: Model) -> Element(Msg) {
  element.fragment([
    html.button(
      [
        attribute.aria_expanded(model.open),
        event.on_click(UserClickedToggle),
      ],
      [html.text(model.label)],
    ),
    component.default_slot([attribute.inert(!model.open)], []),
  ])
}
```
