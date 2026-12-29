# Rust — `impl/rust`

Implementación en Rust de [SPEC.md](../../SPEC.md). / Rust implementation of [SPEC.md](../../SPEC.md).

Run all commands from the `lang-bench` root. / Ejecuta todos los comandos desde la raíz de `lang-bench`.

Requires `rustc`. / Requiere `rustc`.

## Build / Compilar

```
rustc -C opt-level=3 -o impl/rust/wf impl/rust/wf.rs
```

## Run / Ejecutar

```
./impl/rust/wf FILE [N]
./impl/rust/wf data/moby.txt 10
```

## Test / Probar

```
python3 -m pytest tests -k rust -v
```

The binary `impl/rust/wf` is git-ignored, so rebuild it after cloning. / El binario `impl/rust/wf` no está en git; recompílalo tras clonar.
