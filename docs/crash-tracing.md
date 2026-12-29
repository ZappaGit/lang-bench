# Tracing crashes in each language

How to find where a program crashed, for each language in this benchmark. Commands were checked on Ubuntu 22.04 (WSL2) with g++ 11.4, Rust 1.100, Node 22.22, Java 17, Ruby 3.0 and Python 3.10. `gdb` is not installed on that machine; the sections say which steps were not tested.

The most important habit: **read the first lines of the report for the crash, and the first project frame in the stack trace.** Library frames above it are usually not the cause.

## Quick reference

| Language | Kind of crash | What to use | Command |
|---|---|---|---|
| Python | Exception | Traceback (default) | `python3 script.py` |
| Python | Segfault in C code | faulthandler | `python3 -X faulthandler script.py` |
| Node.js | Exception | Stack trace (default) | `node script.js` |
| Java | Exception | Stack trace (default) | `javac -g Main.java && java Main` |
| Java | JVM crash | `hs_err_pid` file (default) | look in the working directory |
| Ruby | Exception | Backtrace (default) | `ruby script.rb` |
| Rust | Panic | Backtrace | `RUST_BACKTRACE=1 ./prog` |
| Rust | Segfault in `unsafe` code | gdb | `rust-gdb ./prog` |
| C / C++ | Any crash | ASan, or gdb with core dumps | see below |

## C and C++

### Build with debug symbols

Without symbols, the trace shows addresses instead of function names and line numbers.

```
g++ -g -O0 -fno-omit-frame-pointer -o prog main.cpp     # while debugging
g++ -g -O2 -o prog main.cpp                             # release builds
```

### Option 1: AddressSanitizer (no debugger needed)

```
g++ -g -O0 -fno-omit-frame-pointer -fsanitize=address -o prog main.cpp
./prog input.txt
```

ASan prints the crash and the stack with file and line. Verified on the 2013 program in `legacy/cpp-2013/`, which crashed on `moby.txt`:

```
==326143==ERROR: AddressSanitizer: stack-overflow on address 0x7ffd67a370f8
    #0 0x556ed66aab42 in main main.cpp:30
```

Line 30 is the line that declares the large stack arrays.

### Option 2: gdb

Install once (Ubuntu/Debian): `sudo apt install gdb`.

```
gdb ./prog
(gdb) run input.txt        # runs until the crash
(gdb) bt                   # call stack
(gdb) bt full              # call stack with local variables
(gdb) frame 1              # move to frame 1
(gdb) info locals          # locals in that frame
(gdb) print ptr            # value of an expression
(gdb) thread apply all bt  # stacks of all threads
```

### Option 3: core dumps (crash already happened, or only in production)

```
ulimit -c unlimited        # allow core files, before the crash
./prog input.txt           # the crash writes a core file
gdb ./prog core            # open the core, then use bt
```

On systemd systems, `coredumpctl gdb ./prog` opens the latest core. Check where cores go with `cat /proc/sys/kernel/core_pattern`. On WSL that pattern is piped to a WSL handler, so core files may not appear as normal files there; this part was not tested on WSL.

Windows (MSVC): compile with `/Zi` and link with `/DEBUG`, run under Visual Studio with F5, and read the call stack window. Not tested here.

## Python

An uncaught exception prints a traceback. Read it from the bottom up: the last lines are the innermost call.

```
python3 script.py
```

A segfault inside C code (for example a C extension or `ctypes`) prints no traceback by default. `faulthandler` prints the Python stack at the moment of the crash. Verified:

```
$ python3 -X faulthandler -c "import ctypes; ctypes.string_at(0)"
Fatal Python error: Segmentation fault

Current thread 0x00007f21b39ba000 (most recent call first):
  File "/usr/lib/python3.10/ctypes/__init__.py", line 517 in string_at
  File "<string>", line 1 in <module>
```

To enable it for every run, set `PYTHONFAULTHANDLER=1`.

## Node.js

An uncaught error prints the source line, the error, and the stack with file, line and column. Verified:

```
$ node -e 'function inner(){ null.x } function outer(){ inner() } outer()'
TypeError: Cannot read properties of null (reading 'x')
    at inner ([eval]:1:24)
    at outer ([eval]:1:46)
```

- Deep stacks are cut off at 10 frames. Raise the limit with `node --stack-trace-limit=50 script.js`.
- For transpiled code (TypeScript, bundles), add `--enable-source-maps` to get the original file and line.
- A crash inside a native addon is rare in plain JavaScript. If it happens, use the gdb steps from the C++ section on the `node` process. Not tested here.

## Java

An uncaught exception prints the exception and the stack. Verified with a null string:

```
$ java Crash.java
Exception in thread "main" java.lang.NullPointerException: Cannot invoke "String.length()" because "<local0>" is null
	at Crash.inner(Crash.java:2)
	at Crash.main(Crash.java:3)
```

- The message shows `<local0>` because the source launcher did not keep variable names. Compile with `javac -g` to get names in the message. Not tested here.
- If the JVM itself crashes, it writes an `hs_err_pid<pid>.log` file in the working directory with the native and Java stacks. Not tested here.
- For a program that hangs instead of crashing, `jstack <pid>` prints the thread stacks. Not tested here.

## Ruby

An uncaught exception prints the error and the call chain. Read the first line for the error and the first `from` lines for the caller. Verified:

```
$ ruby -e 'def inner; nil.x; end; def outer; inner; end; outer'
-e:1:in `inner': undefined method `x' for nil:NilClass (NoMethodError)
	from -e:1:in `outer'
	from -e:1:in `<main>'
```

A segfault inside a C extension makes Ruby print a `[BUG]` report with the Ruby backtrace. Not tested here. For the native frames, use gdb as in the C++ section.

## Rust

### Panics

Set `RUST_BACKTRACE=1` to print the stack when a panic happens. Use `RUST_BACKTRACE=full` for every frame. Verified:

```
$ RUST_BACKTRACE=1 ./p
thread 'main' (326218) panicked at p.rs:1:70:
index out of bounds: the len is 2 but the index is 5
stack backtrace:
```

The `panicked at file:line:column` line is the crash location. Build with `rustc -g` (or keep debug info in cargo's default debug profile) to get file and line in the backtrace.

### Segfaults in `unsafe` code

Panics are reported; segfaults are not. Use gdb. `rust-gdb` is a wrapper that prints Rust types correctly, and it ships with the rustup toolchain. Not tested here.

```
rust-gdb ./prog
(gdb) run
(gdb) bt
```

## Checklist

1. Build with debug symbols (`-g`, or `javac -g`).
2. Reproduce the crash on a small input first.
3. Read the report from the top: the error or panic line, then the first frame in your own code.
4. If the crash is native (segfault, JVM crash), use ASan or gdb, or a core dump.
