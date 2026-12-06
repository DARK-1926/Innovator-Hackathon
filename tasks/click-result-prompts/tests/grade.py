"""Compute the Harbor reward from pytest outcomes. Rule (from the participant guide):
any pass_to_pass failure -> 0.0; all fail_to_pass pass -> 1.0; else fraction of f2p passing."""
import json
import sys

outcomes = json.load(open(sys.argv[1]))
f2p = json.load(open(sys.argv[2]))
p2p = json.load(open(sys.argv[3]))
bad_p2p = [t for t in p2p if outcomes.get(t) != "passed"]
ok_f2p = [t for t in f2p if outcomes.get(t) == "passed"]
if bad_p2p:
    reward = 0.0
elif len(ok_f2p) == len(f2p):
    reward = 1.0
else:
    reward = len(ok_f2p) / len(f2p)
print(json.dumps({"reward": reward, "f2p_passed": len(ok_f2p), "f2p_total": len(f2p),
                  "p2p_failed": bad_p2p[:20], "p2p_failed_count": len(bad_p2p)}))
open("/logs/verifier/reward.txt", "w").write(f"{reward}\n")
