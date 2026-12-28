# /// script
# requires-python = ">=3.12"
# ///
"""Run every example the site shows, on the published packages, and compare the output.

    uv run --script scripts/check_examples.py            # check
    uv run --script scripts/check_examples.py --update   # record new output

Each example runs in its own temporary folder, which is removed at the end.
"""

from __future__ import annotations

import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "_includes" / "examples"
# Pynenc looks for triggers every few minutes by default; the check cannot wait that long.
FAST = {
    "PYNENC__ATOMIC_SERVICE_INTERVAL_MINUTES": "0.01",
    "PYNENC__ATOMIC_SERVICE_CHECK_INTERVAL_MINUTES": "0.005",
    "PYNENC__ATOMIC_SERVICE_SPREAD_MARGIN_MINUTES": "0",
    "PYNENC__ATOMIC_SERVICE_MAX_START_SLOT_FRACTION": "1.0",
}
# Fires every 10 seconds for 25 seconds: two or three lines, by the second it starts.
REPEATS = {"rustvello/schedule"}
EXTRAS = {"rustvello/agent": "rustvello[pydantic-ai]"}
ENV = {
    "cistell/settings": {"CONFIG__PORT": "9000", "CONFIG__CONFIGSHOP__API_KEY": "not-shown"},
    "cistell/combine": {"CONFIG__CONFIGREDIS__REDIS_HOST": "redis-1"},
}


def run(argv: list[str], package: str, folder: Path, env: dict[str, str]) -> subprocess.Popen[str]:
    command = ["uv", "run", "--quiet", "--isolated", "--no-project", "--with", package, *argv]
    return subprocess.Popen(
        command, cwd=folder, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        env={**os.environ, "PYTHONPATH": ".", **env}, start_new_session=True,
    )


def stop(process: subprocess.Popen[str]) -> str:
    if process.poll() is None:
        os.killpg(process.pid, signal.SIGTERM)
    return process.communicate(timeout=30)[0]


def plain(name: str, folder: Path) -> str:
    package, _, module = name.partition("/")
    process = run(["python", f"{module}.py"], EXTRAS.get(name, package), folder, ENV.get(name, {}))
    try:
        out, err = process.communicate(timeout=120)
    except subprocess.TimeoutExpired:
        stop(process)
        raise
    if process.returncode:
        raise RuntimeError(err[-800:])
    return out


def with_runner(name: str, folder: Path) -> str:
    """A worker in one process, the caller in another, as in production."""
    package, _, module = name.partition("/")
    worker = ["pynenc", "--app", f"{module}.app", "runner", "start"]
    if package == "rustvello":
        worker = ["python", "-m", "rustvello.worker", f"{module}:app", "--workers", "8"]
    runner = run(worker, package, folder, FAST)
    try:
        time.sleep(3)
        caller = run(["python", "call.py"], package, folder, FAST)
        out, err = caller.communicate(timeout=60)
        if caller.returncode:
            raise RuntimeError(err[-800:])
        if module == "chain":
            time.sleep(6)
    finally:
        log = stop(runner)
    printed = [line for line in log.splitlines() if line[:1].isalpha() and "pynenc" not in line.lower()]
    noise = ("Starting runner", "RUNNER SHUTDOWN", "sys:", "Traceback")
    return "".join(f"{line}\n" for line in printed if not line.startswith(noise)) + out


def piceli(name: str, folder: Path) -> str:
    argv = ["piceli", "render", "webapp.py:app", "--env", "staging", "--diff-env", "prod"]
    if name == "piceli/hello":
        argv = ["piceli", "render", "hello.py:app", "--namespace", "hello"]
    out, err = run(argv, "piceli", folder, {}).communicate(timeout=120)
    return out or err


def check(source: Path) -> tuple[str, str, str]:
    name = str(source.relative_to(EXAMPLES).with_suffix(""))
    folder = Path(tempfile.mkdtemp(prefix="example-"))
    try:
        shutil.copy(source, folder)
        call = source.with_name(source.stem + ".call.py")
        if call.exists():
            shutil.copy(call, folder / "call.py")
        how = with_runner if call.exists() else piceli if name.startswith("piceli/") else plain
        return name, how(name, folder).strip() + "\n", ""
    except Exception as error:  # noqa: BLE001  report every failure, keep going
        return name, "", f"{type(error).__name__}: {error}"
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def main() -> int:
    sources = [p for p in sorted(EXAMPLES.glob("*/*.py")) if not p.name.endswith(".call.py")]
    wanted = [a for a in sys.argv[1:] if not a.startswith("--")]
    sources = [s for s in sources if not wanted or any(w in str(s) for w in wanted)]
    failed = 0
    with ThreadPoolExecutor(4) as pool:
        for name, out, error in pool.map(check, sources):
            expected = EXAMPLES / f"{name}.out"
            if not error and "--update" in sys.argv:
                expected.write_text(out)
            lines = set if name in REPEATS else sorted
            same = not error and expected.exists() and lines(expected.read_text().split("\n")) == lines(out.split("\n"))
            failed += not same
            print("ok  " if same else "FAIL", name, error or ("" if same else f"\n{out}"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
