# Rastrear fallos en cada lenguaje

Cómo encontrar dónde falló un programa, para cada lenguaje de este benchmark. Los comandos se comprobaron en Ubuntu 22.04 (WSL2) con g++ 11.4, Rust 1.100, Node 22.22, Java 17, Ruby 3.0 y Python 3.10. `gdb` no está instalado en esa máquina; las secciones indican qué pasos no se probaron.

El hábito más importante: **lee las primeras líneas del informe para ver el fallo, y el primer marco de tu propio código en la pila.** Los marcos de librerías que están encima suelen no ser la causa.

## Referencia rápida

| Lenguaje | Tipo de fallo | Qué usar | Comando |
|---|---|---|---|
| Python | Excepción | Traceback (por defecto) | `python3 script.py` |
| Python | Segfault en código C | faulthandler | `python3 -X faulthandler script.py` |
| Node.js | Excepción | Stack trace (por defecto) | `node script.js` |
| Java | Excepción | Stack trace (por defecto) | `javac -g Main.java && java Main` |
| Java | Caída de la JVM | Archivo `hs_err_pid` (por defecto) | busca en el directorio de trabajo |
| Ruby | Excepción | Backtrace (por defecto) | `ruby script.rb` |
| Rust | Panic | Backtrace | `RUST_BACKTRACE=1 ./prog` |
| Rust | Segfault en código `unsafe` | gdb | `rust-gdb ./prog` |
| C / C++ | Cualquier fallo | ASan, o gdb con core dumps | ver abajo |

## C y C++

### Compilar con símbolos de depuración

Sin símbolos, la traza muestra direcciones en lugar de nombres de función y números de línea.

```
g++ -g -O0 -fno-omit-frame-pointer -o prog main.cpp     # mientras depuras
g++ -g -O2 -o prog main.cpp                             # versiones de release
```

### Opción 1: AddressSanitizer (sin depurador)

```
g++ -g -O0 -fno-omit-frame-pointer -fsanitize=address -o prog main.cpp
./prog input.txt
```

ASan muestra el fallo y la pila con archivo y línea. Comprobado con el programa de 2013 en `legacy/cpp-2013/`, que fallaba con `moby.txt`:

```
==326143==ERROR: AddressSanitizer: stack-overflow on address 0x7ffd67a370f8
    #0 0x556ed66aab42 in main main.cpp:30
```

La línea 30 es la que declara los arrays grandes en la pila.

### Opción 2: gdb

Instalación única (Ubuntu/Debian): `sudo apt install gdb`.

```
gdb ./prog
(gdb) run input.txt        # ejecuta hasta el fallo
(gdb) bt                   # pila de llamadas
(gdb) bt full              # pila con variables locales
(gdb) frame 1              # ir al marco 1
(gdb) info locals          # variables locales de ese marco
(gdb) print ptr            # valor de una expresión
(gdb) thread apply all bt  # pilas de todos los hilos
```

### Opción 3: core dumps (el fallo ya ocurrió, o solo pasa en producción)

```
ulimit -c unlimited        # permitir archivos core, antes del fallo
./prog input.txt           # el fallo genera un archivo core
gdb ./prog core            # abrir el core y luego usar bt
```

En sistemas con systemd, `coredumpctl gdb ./prog` abre el último core. Para saber dónde se guardan, mira `cat /proc/sys/kernel/core_pattern`. En WSL ese patrón se envía a un manejador de WSL, así que los archivos core puede que no aparezcan como archivos normales; esta parte no se probó en WSL.

Windows (MSVC): compila con `/Zi` y enlaza con `/DEBUG`, ejecuta desde Visual Studio con F5 y lee la ventana de pila de llamadas. No probado aquí.

## Python

Una excepción no capturada imprime un traceback. Léelo de abajo arriba: las últimas líneas son la llamada más interna.

```
python3 script.py
```

Un segfault dentro de código C (por ejemplo una extensión en C o `ctypes`) no imprime traceback por defecto. `faulthandler` imprime la pila de Python en el momento del fallo. Comprobado:

```
$ python3 -X faulthandler -c "import ctypes; ctypes.string_at(0)"
Fatal Python error: Segmentation fault

Current thread 0x00007f21b39ba000 (most recent call first):
  File "/usr/lib/python3.10/ctypes/__init__.py", line 517 in string_at
  File "<string>", line 1 in <module>
```

Para activarlo en todas las ejecuciones, define `PYTHONFAULTHANDLER=1`.

## Node.js

Un error no capturado imprime la línea de código, el error y la pila con archivo, línea y columna. Comprobado:

```
$ node -e 'function inner(){ null.x } function outer(){ inner() } outer()'
TypeError: Cannot read properties of null (reading 'x')
    at inner ([eval]:1:24)
    at outer ([eval]:1:46)
```

- Las pilas profundas se cortan a 10 marcos. Sube el límite con `node --stack-trace-limit=50 script.js`.
- Para código transpilado (TypeScript, bundles), añade `--enable-source-maps` para ver el archivo y la línea originales.
- Un fallo dentro de un addon nativo es raro en JavaScript puro. Si ocurre, usa los pasos de gdb de la sección de C++ sobre el proceso `node`. No probado aquí.

## Java

Una excepción no capturada imprime la excepción y la pila. Comprobado con una cadena nula:

```
$ java Crash.java
Exception in thread "main" java.lang.NullPointerException: Cannot invoke "String.length()" because "<local0>" is null
	at Crash.inner(Crash.java:2)
	at Crash.main(Crash.java:3)
```

- El mensaje muestra `<local0>` porque el lanzador de código fuente no guardó los nombres de variables. Compila con `javac -g` para que aparezcan los nombres. No probado aquí.
- Si la propia JVM falla, escribe un archivo `hs_err_pid<pid>.log` en el directorio de trabajo, con las pilas nativa y de Java. No probado aquí.
- Si un programa se cuelga en lugar de fallar, `jstack <pid>` imprime las pilas de los hilos. No probado aquí.

## Ruby

Una excepción no capturada imprime el error y la cadena de llamadas. La primera línea indica el error y las primeras líneas `from` indican quién llamó. Comprobado:

```
$ ruby -e 'def inner; nil.x; end; def outer; inner; end; outer'
-e:1:in `inner': undefined method `x' for nil:NilClass (NoMethodError)
	from -e:1:in `outer'
	from -e:1:in `<main>'
```

Un segfault dentro de una extensión en C hace que Ruby imprima un informe `[BUG]` con el backtrace de Ruby. No probado aquí. Para los marcos nativos, usa gdb como en la sección de C++.

## Rust

### Panics

Define `RUST_BACKTRACE=1` para imprimir la pila cuando ocurre un panic. Usa `RUST_BACKTRACE=full` para ver todos los marcos. Comprobado:

```
$ RUST_BACKTRACE=1 ./p
thread 'main' (326218) panicked at p.rs:1:70:
index out of bounds: the len is 2 but the index is 5
stack backtrace:
```

La línea `panicked at archivo:línea:columna` indica dónde falló. Compila con `rustc -g` (o usa el perfil de depuración por defecto de cargo) para que la pila muestre archivo y línea.

### Segfaults en código `unsafe`

Los panics se informan; los segfaults no. Usa gdb. `rust-gdb` es un envoltorio que muestra bien los tipos de Rust, y viene con la toolchain de rustup. No probado aquí.

```
rust-gdb ./prog
(gdb) run
(gdb) bt
```

## Lista de comprobación

1. Compila con símbolos de depuración (`-g`, o `javac -g`).
2. Reproduce el fallo primero con una entrada pequeña.
3. Lee el informe desde arriba: la línea del error o panic, y después el primer marco de tu propio código.
4. Si el fallo es nativo (segfault, caída de la JVM), usa ASan, gdb o un core dump.
