import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tests.fabriquer import main as fabriquer

RACINE = Path(__file__).parent.parent


@pytest.fixture(scope="session", autouse=True)
def faux(tmp_path_factory):
    """Faux prêts passés par dbt, dans un dossier à part. La vraie base n'est jamais touchée."""
    d = tmp_path_factory.mktemp("faux")
    fabriquer(d / "brut")
    os.environ["RISQUE_BRUT"] = (d / "brut").as_posix()
    os.environ["RISQUE_BASE"] = (d / "prets.duckdb").as_posix()
    os.environ["RISQUE_RAPPORTS"] = (d / "rapports").as_posix()
    os.environ["MLFLOW_TRACKING_URI"] = f"sqlite:///{(d / 'mlflow.db').as_posix()}"
    dbt = shutil.which("dbt", path=str(Path(sys.executable).parent)) or shutil.which("dbt")
    r = subprocess.run(
        [dbt, "build", "--profiles-dir", ".", "--target-path", str(d / "cible"), "--log-path", str(d)],
        cwd=RACINE / "transformations",
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert r.returncode == 0, r.stdout
    os.chdir(d)
    return d
