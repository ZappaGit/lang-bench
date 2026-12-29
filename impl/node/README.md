# Node.js — `impl/node`

Implementación en Node.js de [SPEC.md](../../SPEC.md). / Node.js implementation of [SPEC.md](../../SPEC.md).

Run all commands from the `lang-bench` root. / Ejecuta todos los comandos desde la raíz de `lang-bench`.

Requires Node.js. No build step. / Requiere Node.js. No necesita compilación.

## Run / Ejecutar

```
node impl/node/wf.js FILE [N]
node impl/node/wf.js data/moby.txt 10
```

## Test / Probar

```
python3 -m pytest tests -k node -v
```
