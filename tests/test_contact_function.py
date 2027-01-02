from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is required to test the Pages Function")
def test_contact_function_validation_storage_and_redirects():
    subprocess.run(
        ["node", str(ROOT / "tests" / "contact_function.test.mjs")],
        check=True,
        cwd=ROOT,
    )
    subprocess.run(
        ["node", str(ROOT / "tests" / "canonical_middleware.test.mjs")],
        check=True,
        cwd=ROOT,
    )
