# Live demo

Allow about three minutes. Start at the repository root with the Python environment and GCC ready. On PowerShell, use `& $py` for `python` and run `.\demo\demo.exe` after linking to `demo/demo.exe`. If Windows Application Control blocks the executable, use the Linux instructions in WSL.

## Run the generated C from PowerShell

From the project root, use Ubuntu through WSL if Windows blocks the executable. If `demo/demo.c` is missing, first run `python -m unic demo/demo.uc` in the activated Python environment.

```powershell
wsl.exe -d Ubuntu -- gcc -std=c11 -Wall demo/demo.c demo/log.c -o demo/demo
if ($LASTEXITCODE -eq 0) { wsl.exe -d Ubuntu -- ./demo/demo }
```

## 1. Predict the units

Open [demo.uc](demo.uc). Ask the audience what units distance divided by time produces. Point to the force signature and the alias `N = kg*m/s^2`. The pipe passes the mass as the first argument to `force`, then passes the result to `print`.

## 2. Run the program

```sh
python -m unic demo/demo.uc
gcc -std=c11 -Wall demo/demo.c demo/log.c -o demo/demo
./demo/demo
```

Expected standard output

```text
10.4384 m/s
686 kg*m/s^2
```

The C helper writes `log opened` and `log closed` once each to standard error. If the terminal combines streams, buffering can change their apparent order. Open `demo/demo.c` and point to the saved return value, the call to `log_close`, and the final return. The generated arithmetic uses ordinary C doubles.

## 3. Introduce a unit error

Open [invalid.uc](invalid.uc) and ask which token the compiler will flag.

```sh
python -m unic demo/invalid.uc
```

```text
demo/invalid.uc:6:21: error E03: cannot add [m] and [s]
```

Column 21 is the plus sign. The compiler exits with status 1 before it writes a C file.

## 4. Show a loop exit

Run the focused test below. Open the `continue` case in [the program tests](../tests/test_programs.py). The middle iteration skips the body message but still prints 1 before advancing the counter.

```sh
python -m pytest -q tests/test_programs.py -k continue
```
