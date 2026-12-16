# Erlang FFI

```gleam
// src/app/beam.gleam
import gleam/erlang/atom.{type Atom}

@external(erlang, "crypto", "hash")
fn crypto_hash(algorithm: Atom, data: BitArray) -> BitArray

pub fn sha256(data: BitArray) -> BitArray {
  crypto_hash(atom.create("sha256"), data)
}

/// Erlang returns a plain `ok`, which is not a Gleam `Result`, so this needs
/// an FFI file to translate.
@external(erlang, "app_beam_ffi", "delete_file")
pub fn delete_file(path: String) -> Result(Nil, Atom)
```

```erlang
% src/app_beam_ffi.erl
-module(app_beam_ffi).
-export([delete_file/1]).

delete_file(Path) ->
    case file:delete(Path) of
        ok -> {ok, nil};
        {error, Reason} -> {error, Reason}
    end.
```

```gleam
// test/app/beam_test.gleam
import app/beam
import gleam/bit_array
import gleam/erlang/atom

pub fn sha256_test() {
  assert bit_array.byte_size(beam.sha256(<<"hello">>)) == 32
}

pub fn delete_missing_file_test() {
  assert beam.delete_file("does-not-exist") == Error(atom.create("enoent"))
}
```
