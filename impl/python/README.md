# Python — `impl/python`

Implementación de referencia de [SPEC.md](../../SPEC.md). Los archivos `tests/golden/` se generan con ella. / Reference implementation of [SPEC.md](../../SPEC.md). The `tests/golden/` files are generated from it.

Run all commands from the `lang-bench` root. / Ejecuta todos los comandos desde la raíz de `lang-bench`.

Requires Python 3. No build step. / Requiere Python 3. No necesita compilación.

## Run / Ejecutar

```
python3 impl/python/wf.py FILE [N]
python3 impl/python/wf.py data/moby.txt 10
```

## Test / Probar

```
python3 -m pytest tests -k python -v
```

## Regenerate golden files / Regenerar los golden

```
python3 scripts/make_golden.py
```
