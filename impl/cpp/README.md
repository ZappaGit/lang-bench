# C++17 — `impl/cpp`

Implementación en C++17 de [SPEC.md](../../SPEC.md). / C++17 implementation of [SPEC.md](../../SPEC.md).

Run all commands from the `lang-bench` root. / Ejecuta todos los comandos desde la raíz de `lang-bench`.

## Build / Compilar

```
g++ -O2 -std=c++17 -Wall -Wextra -o impl/cpp/wf impl/cpp/wf.cpp
```

## Run / Ejecutar

```
./impl/cpp/wf FILE [N]
./impl/cpp/wf data/moby.txt 10
```

## Test / Probar

```
python3 -m pytest tests -k cpp -v
```

The binary `impl/cpp/wf` is git-ignored, so rebuild it after cloning. / El binario `impl/cpp/wf` no está en git; recompílalo tras clonar.
