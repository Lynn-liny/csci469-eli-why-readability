"""One-time evaluation on the held-out test splits of P, G and OSE. Run once, at the end.

Run: python final_test.py --confirm-final
Writes outputs/test/ (the same tables as run_all.py writes for dev) and
outputs/test/TEST_RUN_LOG.json (git commit, time). Refuses to run again once
the log exists, so the test splits are evaluated exactly once. Run it only
after every measure, its direction and all settings are frozen on dev.
"""

import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import run_all

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--confirm-final", action="store_true",
                        help="Required: confirms all measures are frozen.")
    parser.add_argument("--output", type=Path, default=ROOT / "outputs" / "test")
    args = parser.parse_args()
    log = args.output / "TEST_RUN_LOG.json"
    if not args.confirm_final:
        parser.error("Pass --confirm-final once every measure is frozen on dev.")
    if log.exists():
        parser.error(f"The test splits were already evaluated (see {log}). They are used only once.")
    git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    commit, dirty = git("rev-parse", "HEAD"), git("status", "--porcelain", "--untracked-files=no")
    run_all.evaluate_split("test", args.output)
    log.write_text(json.dumps({
        "commit": commit,
        "uncommitted_changes_to_tracked_files": dirty.splitlines(),
        "time_utc": datetime.now(timezone.utc).isoformat(),
    }, indent=2) + "\n")
    print((args.output / "main_tables.md").read_text())


if __name__ == "__main__":
    main()
