"""pytest plugin: record {nodeid: outcome} to $OUTCOMES_FILE (exact ids, no junit parsing)."""
import json
import os

_out = {}


def pytest_runtest_logreport(report):
    if report.when == "call" or (report.when == "setup" and report.outcome != "passed"):
        _out[report.nodeid] = "passed" if report.outcome == "passed" and report.when == "call" else (
            "skipped" if report.outcome == "skipped" else "failed")


def pytest_collectreport(report):
    if report.failed:
        _out["COLLECT_ERROR::" + report.nodeid] = "failed"


def pytest_sessionfinish(session):
    with open(os.environ.get("OUTCOMES_FILE", "/tmp/outcomes.json"), "w") as f:
        json.dump(_out, f)
