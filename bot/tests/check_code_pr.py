"""A pull request that changes no file under submissions/ is a code change, not a build submission (owner,
2026-11-30, ops #103: a correct fix was closed within 2 minutes). The bot leaves it open for the maintainer, comments
once, and never runs submission checks on it. A PR that mixes submissions/ with other files is still closed, and
ordinary submissions keep every rule."""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOT = HERE.parent / "rahbot"
tmp = Path(tempfile.mkdtemp())
fx = tmp / "fx"
shutil.copytree(HERE / "fixtures" / "poll" / "versions", fx / "versions")
sub = {"number": 1, "author": "alice", "branch": "rah/7eec4904a145d203", "head": "1-alice1",
       "files": [{"path": "submissions/alice/7eec4904a145d203.json", "changeType": "ADDED"}],
       "content_file": "versions/alice1.json"}
code = {"number": 20, "author": "carol", "branch": "fix-graph", "head": "20-a",
        "files": [{"path": "cli/riemann-at-home", "changeType": "MODIFIED"},
                  {"path": "cli/tests/test_cli.py", "changeType": "MODIFIED"}],
        "content_file": "versions/alice1.json"}
mixed = {"number": 21, "author": "dave", "branch": "rah/2e90ccec795d2f5b", "head": "21-a",
         "files": [{"path": "submissions/dave/2e90ccec795d2f5b.json", "changeType": "ADDED"},
                   {"path": "cli/riemann-at-home", "changeType": "MODIFIED"}],
         "content_file": "versions/aliceB1.json"}
code2 = dict(code, head="20-b")                         # a new commit on the code PR
(fx / "rounds.json").write_text(json.dumps([
    {"now": "2026-11-20T00:00:00Z", "prs": [sub, code, mixed]},
    {"now": "2026-11-20T00:10:00Z", "prs": [sub, code2]},
]))
work = tmp / "work"
out = []
for r in (1, 2):
    p = subprocess.run([sys.executable, "-I", str(BOT), "poll", "--fixtures", str(fx), "--round", str(r),
                        "--workdir", str(work)], capture_output=True, text=True)
    out.append(p.stdout + p.stderr)
    print(f"--- round {r}\n" + out[-1])
r1, r2 = out
fails = []
def need(cond, msg):
    if not cond: fails.append(msg)
need("gh pr close 20" not in r1 + r2, "a code-only PR was closed")
need(r1.count("gh pr comment 20") == 1, "a code-only PR must get exactly one comment in round 1")
need("gh pr comment 20" not in r2, "a code-only PR was commented on again")
need("#20 carol: CODE CHANGE" in r1, "the log must say the PR is a code change")
need("REJECT" not in "\n".join(l for l in (r1 + r2).splitlines() if l.startswith("#20")), "submission checks ran on a code PR")
need("gh pr close 21" in r1 and "#21 dave: CLOSE (the PR changes 2 files" in r1, "a mixed PR must still be closed")
need("#1 alice: ACCEPT version" in r1, "an ordinary submission must still be accepted")
need("gh pr close 1" not in r1 + r2, "an ordinary submission was closed")
shutil.rmtree(tmp)
if fails:
    print("FAILED:\n  " + "\n  ".join(fails)); sys.exit(1)
print("ok: code-only PR left open with one comment; mixed PR closed; submission unaffected")
