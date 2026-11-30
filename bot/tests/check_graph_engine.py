"""Tool 1.4.0 (ops #97, #98, 2026-11-29): `build --ninja` compiles every module from one dependency graph, with the
same lean commands as `lake build`; the export must match the reference; records say "build_engine": "graph".
  - "riemann-at-home 1.4.0" is a known tool; older records are still accepted
  - build_engine is optional; "graph" is accepted on 17M and 300K records, any other value or type is refused
  - the speed check is unchanged and passes a graph build's measured pace (2.46x Lake's at its best, #12)
  - CONTRACT.md lists 1.4.0 and documents build_engine
Run from bot/: python3 -I tests/check_graph_engine.py"""
import contextlib, importlib.util, io, json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
_spec = importlib.util.spec_from_file_location("check_v120", HERE / "check_v120.py")
v = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    try:
        _spec.loader.exec_module(v)
    except SystemExit:
        pass
rb, rej17, rej3, rec300, L2, AX, ALL = v.rb, v.rej17, v.rej3, v.rec300, v.L2, v.AX, v.ALL
fails = 0


def check(ok, what):
    global fails
    print(("  ok    " if ok else "  FAIL  ") + what)
    fails += not ok


print("known tools")
check("riemann-at-home 1.4.0" in rb.KNOWN_TOOLS, "1.4.0 is a known tool")
check("riemann-at-home 1.4.1" in rb.KNOWN_TOOLS, "1.4.1 is a known tool (graph build lib leanOptions fix, ops #100)")
check(rej17({**L2, "tool": "riemann-at-home 1.3.0"}) == [], "a 1.3.0 record is still accepted")

print("build_engine")
g = {**L2, "tool": "riemann-at-home 1.4.0", "build_engine": "graph"}
check(rej17(g) == [], f"17M 1.4.0 record with build_engine graph accepted: {rej17(g)}")
check(rej17({**L2, "tool": "riemann-at-home 1.4.0"}) == [], "without build_engine (a lake build) accepted")
check(any("build_engine" in x for x in rej17({**g, "build_engine": "ninja"})), "any other value refused")
check(any("build_engine" in x for x in rej17({**g, "build_engine": True})), "a non-string refused")
w = rec300("2026-11-28T10:00:00Z", "2026-11-28T11:00:00Z", ALL, "kim-graph", whole_proof=True, axioms=AX,
           tool="riemann-at-home 1.4.0", build_engine="graph")
check(rej3(w) == [], f"300K 1.4.0 record with build_engine accepted: {rej3(w)}")

print("speed: unchanged, and a graph build's pace passes")
check((rb.SPEED_REJECT, rb.SPEED_REJECT_PER_CORE) == (12000, 1000), "limits unchanged: max(12,000, 1,000 x cores)/h")
# #12: 254 cores, the graph build's best hour 73,623 modules (Lake's 29,897): 290 per core per hour
check(73623 <= max(rb.SPEED_REJECT, rb.SPEED_REJECT_PER_CORE * 254), "the measured 254-core graph hour passes")
# an 18-core Mac: Lake's best 5 minutes were 482 modules; 2.46x that over an hour is far under the 18,000 limit
check(482 * 12 * 2.46 <= max(rb.SPEED_REJECT, rb.SPEED_REJECT_PER_CORE * 18), "an 18-core graph build's pace passes")

print("CONTRACT.md")
ct = (ROOT / "CONTRACT.md").read_text()
check('"riemann-at-home 1.4.0"' in ct, "CONTRACT lists the 1.4.0 tool")
check('"build_engine": "graph"' in ct and "## Tool 1.4.0" in ct, "CONTRACT documents build_engine")

print(f"FAILURES: {fails}")
sys.exit(1 if fails else 0)
