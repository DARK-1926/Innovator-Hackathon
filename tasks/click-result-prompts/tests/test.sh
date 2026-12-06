#!/bin/bash
# Harbor verifier: copy hidden feature tests into the repo, run the whole suite, grade.
mkdir -p /logs/verifier
cd /app
# integrity: discard anything the solver did to the existing test tree (conftest, config, new test files)
git checkout -q cf19179e8e2fd54c601378cec9e0d21bb12b6fb1 -- tests pytest.ini pyproject.toml tox.ini setup.cfg 2>/dev/null || git checkout -q cf19179e8e2fd54c601378cec9e0d21bb12b6fb1 -- tests
git clean -fdq tests
rm -rf tests/_feature && mkdir -p tests/_feature && cp /tests/feature/*.py tests/_feature/
OUTCOMES_FILE=/tmp/outcomes.json PYTHONPATH=/tests pytest -q -p outcomes_plugin -p no:cacheprovider \
  tests > /logs/verifier/pytest.log 2>&1
python /tests/grade.py /tmp/outcomes.json /tests/fail_to_pass.json /tests/pass_to_pass.json \
  | tee /logs/verifier/grade.json
[ -s /logs/verifier/reward.txt ] || echo 0.0 > /logs/verifier/reward.txt
