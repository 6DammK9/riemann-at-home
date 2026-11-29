"""A re-run on the same computer is a new build with its own build_id (tool 1.3.0, owner 2026-11-29: "the site should
show your best run time"). The bot must accept the 1.3.0 record and rank the person by the faster of the two builds,
even though both come from the same machine."""
import json, shutil, tempfile
from importlib.machinery import SourceFileLoader
from pathlib import Path

here = Path(__file__).resolve().parent
rb = SourceFileLoader("rahbot", str(here.parent / "rahbot")).load_module()
src = here / "fixtures" / "sample" / "main"
tmp = Path(tempfile.mkdtemp())
shutil.copytree(src, tmp / "main")
first = json.loads((src / "carol" / "4c26d9074c27d89e.json").read_text())

assert "riemann-at-home 1.3.0" in rb.KNOWN_TOOLS, "the bot must know tool 1.3.0"
B2 = "fedcba9876543210"
rerun = dict(first, build_id=B2, tool="riemann-at-home 1.3.0", started="2026-11-25T20:00:00Z",
             recorded="2026-11-26T09:00:00Z", busy_seconds=30000)          # same machine as the first build
(tmp / "main" / "carol" / f"{B2}.json").write_text(json.dumps(rerun))
d = rb.build_data([tmp / "main"], firsts={})
p = next(r for r in d["leaderboard"] if (r["who"] or r["name"]) == "carol")["proofs"]["17m"]
assert p["best_seconds"] == 30000, p
assert p["build_seconds"] == first["busy_seconds"], p
shutil.rmtree(tmp)
contract = (here.parent.parent / "CONTRACT.md").read_text()
assert "riemann-at-home 1.3.0" in contract, "CONTRACT.md lists tool 1.3.0"
print("  a re-run on the same computer is its own build and the faster one ranks")
