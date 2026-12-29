# Java — `impl/java`

Implementación en Java de [SPEC.md](../../SPEC.md). / Java implementation of [SPEC.md](../../SPEC.md).

Run all commands from the `lang-bench` root. / Ejecuta todos los comandos desde la raíz de `lang-bench`.

Requires JDK 17 or newer. / Requiere JDK 17 o superior.

## Build / Compilar

```
javac -Xlint:all -Werror -d impl/java impl/java/WordFreq.java
```

This produces `impl/java/WordFreq.class`, which is not versioned (see `.gitignore`).

## Run / Ejecutar

```
java -cp impl/java WordFreq FILE [N]
java -cp impl/java WordFreq data/moby.txt 10
```

## Test / Probar

```
python3 -m pytest tests -k java -v
```
