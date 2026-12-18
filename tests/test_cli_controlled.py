import json
import subprocess
import sys


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "minimal_assertional_english", *args],
        text=True,
        capture_output=True,
        check=False,
    )


def test_cli_validate_success():
    p = run("validate", "John see a dog.")
    assert p.returncode == 0
    data = json.loads(p.stdout)
    assert data["ok"] is True


def test_cli_rewrite():
    p = run("rewrite", "John see a dog.", "--mode", "canonical")
    assert p.returncode == 0
    assert p.stdout.strip() == "John see a dog."
