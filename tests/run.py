#!/usr/bin/env python3
"""Run every suite in this folder. Exits non-zero if any check fails.

    python3 tests/run.py
"""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SUITES = ("test_logic.py", "test_human_only.py", "test_gui.py", "test_vcf.py")


def main() -> int:
    failed = []
    for name in SUITES:
        proc = subprocess.run([sys.executable, os.path.join(HERE, name)],
                              capture_output=True, text=True)
        tail = [l for l in proc.stdout.splitlines() if l.startswith("FAILURES:")]
        print("%-22s %s" % (name, tail[-1] if tail else "DID NOT FINISH"))
        if proc.returncode:
            failed.append(name)
            print(proc.stdout[-2000:] or proc.stderr[-2000:])
    print()
    print("FAILED SUITES:" if failed else "all suites passed", ", ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
