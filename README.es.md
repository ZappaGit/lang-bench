# lang-bench

[Read in English](README.md)

[![Esquema eléctrico de casi 70 lenguajes de programación y precursores, de 1936 a 2026, unidos por descendencia e influencia](docs/images/lenguajes-circuito.png)](docs/images/lenguajes-circuito.png)

<p align="center"><em>90 años de lenguajes de programación, dibujados como un circuito. Haz clic para ampliar.</em></p>

**lang-bench** compara el mismo programa, un contador de frecuencia de palabras, escrito en varios lenguajes. Cada implementación debe producir una salida idéntica byte a byte para la misma entrada, de modo que el benchmark mide los lenguajes y no algoritmos distintos.

El contrato que sigue cada implementación está en [SPEC.md](SPEC.md): línea de comandos, reglas de tokenización, orden de clasificación y formato de salida.

## El mapa

El póster de arriba muestra de dónde vienen los lenguajes de este benchmark. Los seis aparecen en él: Python, C++, Rust, JavaScript (Node.js), Java y Ruby.

- Los **transistores** (círculos grandes) son lenguajes que amplificaron a toda una familia, como C, Lisp o ALGOL.
- Los **diodos** marcan la descendencia directa y las **líneas discontinuas**, la influencia.
- Las **resistencias** marcan un salto de 20 años o más.
- El **altavoz** de la derecha es lo que suena hoy.

Es una interpretación del autor, no una genealogía exacta, y las fechas son aproximadas.

## Estado

| Implementación | Código | Compilación | Tests de conformidad |
|---|---|---|---|
| Python (referencia) | `impl/python/wf.py` | no requiere | pasa |
| C++17 | `impl/cpp/wf.cpp` | ver abajo | pasa |
| Rust | `impl/rust/wf.rs` | ver abajo | pasa |
| Node.js | `impl/node/wf.js` | no requiere | pasa |
| Java | `impl/java/WordFreq.java` | `javac` (ver abajo) | pasa |
| Ruby | `impl/ruby/` | aún no escrita | falla (no existe) |

Última ejecución de tests: 50 pasan, 10 fallan. Los 10 fallos corresponden a la implementación de Ruby, que todavía no existe.

## Uso

```
<impl> FICHERO [N]
```

- `FICHERO`: archivo de texto en UTF-8.
- `N`: número de filas a imprimir. Por defecto `20`. `0` imprime todas las filas.

Ejemplo con la implementación de referencia en Python:

```
python3 impl/python/wf.py data/moby.txt 10
```

La salida es una línea por token: `<cuenta>TAB<token>`.

## Compilación

Python y Node.js se ejecutan directamente y no necesitan paso de compilación.

```
g++ -O2 -std=c++17 -Wall -Wextra -o impl/cpp/wf impl/cpp/wf.cpp
rustc -C opt-level=3 -o impl/rust/wf impl/rust/wf.rs
javac -Xlint:all -Werror -d impl/java impl/java/WordFreq.java
```

## Tests

Instala `pytest` y luego, desde la raíz del repositorio:

```
python3 -m pytest tests -v
```

La suite ejecuta cada implementación como subproceso y comprueba:

- las salidas calculadas a mano para los ficheros de `tests/fixtures/` (incluidas las tildes del español y casos límite),
- que `N` limita la salida como prefijo de la salida completa,
- el límite por defecto de 20 filas,
- los códigos de salida y los mensajes de error si falta el argumento (`2`) o el fichero (`1`),
- la igualdad byte a byte con las salidas de referencia para `data/moby.txt` y `data/quijote.txt`.

Las implementaciones cuyo binario o script no existe se marcan como fallos, no se omiten.

## Ficheros de referencia (golden)

`tests/golden/` se genera con la implementación de referencia en Python. No edites estos ficheros a mano. Para regenerarlos:

```
python3 scripts/make_golden.py
```

## Rastrear fallos

Cómo encontrar dónde falla un programa en cada lenguaje, con comandos comprobados: [docs/crash-tracing.es.md](docs/crash-tracing.es.md).

## Estructura

```
SPEC.md          contrato común a todas las implementaciones
impl/            un directorio por lenguaje
data/            entradas del benchmark (moby.txt, quijote.txt)
tests/           tests de conformidad, fixtures, salidas esperadas y golden
scripts/         registro de implementaciones y generador de golden
legacy/          versión anterior en C++ (2013), conservada como referencia
docs/articles/   artículos, en en/ y es/
docs/images/     imágenes usadas en la documentación
results/         resultados del benchmark (vacío)
```

## Pendiente

- La especificación remite a `impl/*/README.md` para los flags de compilación de cada lenguaje. Esos ficheros aún no existen.
- Falta la implementación de Ruby.
- Los binarios `impl/rust/wf` e `impl/cpp/wf` están versionados como salidas de compilación, no como código fuente.
- El repositorio todavía no tiene commits.
