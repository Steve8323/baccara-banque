"""Compile and run the physical audit. Supply the production executable as argv[1]."""
from hashlib import sha256
from pathlib import Path
from subprocess import Popen, PIPE, run
from sys import argv
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
EXPECTED = 197472, "135d1ed2b0bbfa72d4a82ce6e3a9b87bb7bd6cb8aba9f6cf38343e3da9dbe679"


def stream(executable):
    h, rows = sha256(), 0
    with Popen([str(executable)], stdout=PIPE) as task:
        while chunk := task.stdout.read(65536):
            h.update(chunk)
            rows += chunk.count(b"\n")
    if task.returncode:
        raise RuntimeError(f"{executable.name} exited {task.returncode}")
    print(executable.name, rows, h.hexdigest(), flush=True)
    return rows, h.hexdigest()


if __name__ == "__main__":
    production = Path(argv[1]).resolve() if len(argv)>1 else HERE.parent / "counts"
    with TemporaryDirectory(dir=HERE) as tmp:
        audit = Path(tmp) / "ordered"
        run(["cc", "-O1", "-std=c11", str(HERE / "ordered.c"), "-o", str(audit)], check=True)
        audited = stream(audit)
    actual = stream(production)
    if audited != actual or actual != EXPECTED:
        raise ValueError("physical ledger streams or pinned reference differ")
    print("PASS six-deck physical ledger")
