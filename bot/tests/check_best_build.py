"""Fastest time ranks each person by their FASTEST whole build of a proof (owner, 2026-11-29, ops #75): a volunteer's
second 17M build took 9 h 32 m of busy time after a first one of 12 h 56 m, and the list kept the 12 h 56 m.
The first-finish date, build_seconds (the first finish) and the First to finish order stay as they were."""
import json, re, shutil, tempfile
from importlib.machinery import SourceFileLoader
from pathlib import Path

here = Path(__file__).resolve().parent
rb = SourceFileLoader("rahbot", str(here.parent / "rahbot")).load_module()
src = here / "fixtures" / "sample" / "main"
tmp = Path(tempfile.mkdtemp())
shutil.copytree(src, tmp / "main")
first = json.loads((src / "carol" / "4c26d9074c27d89e.json").read_text())

# a second whole 17M build by the same person, later, faster, on another computer
B2 = "0123456789abcdef"
second = dict(first, build_id=B2, started="2026-11-25T00:00:00Z", recorded="2026-11-25T10:00:00Z", busy_seconds=34300,
              machine=dict(first["machine"], cpu="Fast Test CPU 64-Core"))
(tmp / "main" / "carol" / f"{B2}.json").write_text(json.dumps(second))

firsts = {}
d = rb.build_data([tmp / "main"], firsts=firsts)
row = next(r for r in d["leaderboard"] if (r["who"] or r["name"]) == "carol")
p = row["proofs"]["17m"]
assert p.get("best_seconds") == 34300, p                        # ranks by the faster second build
assert p.get("best_machine") == "Fast Test CPU 64-Core", p      # and shows the computer that made it
assert p["build_seconds"] == first["busy_seconds"], p           # the first finish is unchanged
assert p["finished"] == first["recorded"] and row["finished"] == first["recorded"], (p, row)

# a later re-record of the second build can't change its time once it was seen whole
again = dict(second, recorded="2026-11-26T10:00:00Z", started="2026-11-25T00:00:00Z", busy_seconds=90000)
(tmp / "main" / "carol" / f"{B2}.json").write_text(json.dumps(again))
d = rb.build_data([tmp / "main"], firsts=firsts)
p = next(r for r in d["leaderboard"] if (r["who"] or r["name"]) == "carol")["proofs"]["17m"]
assert p["best_seconds"] == 34300, p
assert p["finished"] == first["recorded"], p

# one build only: best is that build
d = rb.build_data([src])
p = next(r for r in d["leaderboard"] if (r["who"] or r["name"]) == "frank")["proofs"]["17m"]
assert p["best_seconds"] == p["build_seconds"], p

# the page's Fastest time list and FASTEST badge read best_seconds / best_machine
page = (here.parent.parent / "docs" / "index.html").read_text()
assert re.search(r"secs17 = p => p\.proofs\?\.\[\"17m\"\]\?\.best_seconds", page), "Fastest list 17M must use best_seconds"
assert re.search(r"secs3 = p => p3\(p\)\?\.best_seconds", page), "Fastest list 300K must use best_seconds"
assert "best_machine" in page, "Fastest list must show the machine of the fastest build"
assert re.search(r"k\.best_seconds", page), "FASTEST badge must use best_seconds"
contract = (here.parent.parent / "CONTRACT.md").read_text()
assert "best_seconds" in contract and "best_machine" in contract, "CONTRACT.md documents best_seconds/best_machine"
shutil.rmtree(tmp)
print("  Fastest time uses each person's fastest whole build; first finish unchanged; re-records can't move it")
