"""A run without PKG_DATA must report tier 1 as not run, also when an earlier run left its result files in out/.
Usage: python3 test/test_stale_tier1.py   (works in a temporary copy; needs inputs/)"""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with tempfile.TemporaryDirectory() as t:
    c = os.path.join(t, "copy")
    shutil.copytree(ROOT, c)
    # leftovers of an earlier run: our own tier 2 table under the tier 1 name, and an old chain check
    shutil.copy(os.path.join(c, "out", "table2_tier2.csv"), os.path.join(c, "out", "table2_tier1.csv"))
    open(os.path.join(c, "out", "chain_checks.txt"), "w").write("ALL PASS\n")
    env = {k: v for k, v in os.environ.items() if k != "PKG_DATA"}
    subprocess.run(["sh", "run_all.sh"], cwd=c, env=env, check=True, stdout=subprocess.DEVNULL)
    verdict = [l for l in open(os.path.join(c, "out", "checks.txt")) if l.startswith("VERDICT")][0].strip()
    ok = "tier 1 (shipped clean file) not run" in verdict and not os.path.exists(os.path.join(c, "out", "chain_checks.txt"))
print(verdict)
print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
