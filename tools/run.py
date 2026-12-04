"""Dev runner: execute main.py once per case, with /input and /output redirected.

    python3 tools/run.py <case dir> <out dir>

The program's own bytes run unchanged; only the two absolute paths it opens are mapped
onto the given directories, because this sandbox cannot create /input.
"""
import builtins, glob, json, os, pathlib, sys, time

case_dir, out_dir = sys.argv[1], sys.argv[2]
pathlib.Path(out_dir).mkdir(parents=True, exist_ok=True)
source = pathlib.Path("main.py").read_text(encoding="utf-8")
assert '"/input' in source and '"/output' in source, "main.py no longer uses the fixed paths"
code = compile(source, "main.py", "exec")

real_open = builtins.open
real_listdir = os.listdir
current = {"in": "", "out": ""}


def fake_open(file, *args, **kwargs):
    if isinstance(file, str):
        if file.startswith("/input/"):
            file = os.path.join(current["in"], file[7:])
        elif file.startswith("/output/"):
            file = os.path.join(current["out"], file[8:])
    return real_open(file, *args, **kwargs)


def fake_listdir(path="."):
    return real_listdir(current["in"] if path in ("/input", "/input/") else path)


def fake_glob(pattern, **kwargs):
    # The names the grader would show under /input, as the program would see them.
    if pattern.startswith("/input"):
        return ["/input/" + name for name in real_listdir(current["in"])]
    return real_glob(pattern, **kwargs)


builtins.open = fake_open
os.listdir = fake_listdir
real_glob = glob.glob
glob.glob = fake_glob

cases = sorted(p for p in os.listdir(case_dir) if p.endswith(".in"))
staging = os.path.join(out_dir, "_one")
pathlib.Path(staging).mkdir(exist_ok=True)
started = time.time()
for case in cases:
    # Give the program a directory holding this case alone, as the grader does.
    for stale in os.listdir(staging):
        os.remove(os.path.join(staging, stale))
    real_open(os.path.join(staging, case), "wb").write(real_open(os.path.join(case_dir, case), "rb").read())
    current["in"], current["out"] = staging, out_dir
    try:
        exec(code, {"__name__": "__main__"})
    except Exception as err:
        print(f"{case}: CRASH {type(err).__name__}: {err}")
print(f"ran {len(cases)} cases in {time.time() - started:.2f}s")
