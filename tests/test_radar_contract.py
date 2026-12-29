"""Offline integration. Set JOB_RADAR_ROOT when the producer is not a sibling."""
from contextlib import closing
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]


def run(work, *args, expected=0):
    result = subprocess.run([sys.executable, str(ROOT / "scripts/resume_studio_cli.py"),
                             "--data-dir", str(work), *map(str, args)],
                            capture_output=True, encoding="utf8", cwd=work, timeout=30)
    assert result.returncode == expected, result.stderr
    return result.stdout


def test_export_to_import(tmp_path, monkeypatch):
    producer = Path(os.getenv("JOB_RADAR_ROOT", ROOT.parent / "job-radar"))
    if not (producer / "scripts/radar_core/store.py").is_file():
        if "JOB_RADAR_ROOT" in os.environ:
            pytest.fail("Configured job-radar producer unavailable")
        pytest.skip("Standalone checkout without job-radar")
    monkeypatch.syspath_prepend(str(producer / "scripts"))
    from radar_core.render import write_nominations
    from radar_core.scoring import score_all_jobs
    from radar_core.config import DEFAULT_PROFILE
    from radar_core.store import RadarStore

    nom = tmp_path / "nominations.json"
    jud = tmp_path / "judgments.json"
    with closing(RadarStore(tmp_path / "roles.db", jud)) as producer_db:
        producer_db.upsert_company_jobs(producer_db.create_run(), "2026-01-01", "Fixture",
                                        [dict(id="42", title="Analyst", description="SQL")],
                                        complete_coverage=True)
        scored, _ = score_all_jobs(producer_db.load_all_jobs(), {}, DEFAULT_PROFILE, {})
        candidates = write_nominations(scored, DEFAULT_PROFILE, path=nom)
        assert candidates[0]["job_key"] == "Fixture::42"
        assert producer_db.save_judgments([dict(job_key="Fixture::42", willingness=89,
                                               resume_fit=84, gaps=["Demo"])]) == 1
    for path in (nom, jud):
        assert json.loads(path.read_text("utf8"))["schema_version"] == 1
    output = json.loads(run(tmp_path, "import-job-radar", "--nominations", nom,
                            "--judgments", jud, "--query", "analyst"))
    assert output["matched_count"] == 1
    item = output["jobs"][0]
    assert item["judgment"]["job_key"] == item["job_key"] == "Fixture::42"
    assert item["judgment"]["resume_fit"] == 84 and item["judgment"]["gaps"] == ["Demo"]
    assert item["unique_desc"] == "SQL"


def test_version_and_legacy(tmp_path):
    nom, jud = tmp_path / "nom", tmp_path / "jud"
    args = ("import-job-radar", "--nominations", nom, "--judgments", jud)
    nom.write_text('[{"job_key":"A"}]')
    jud.write_text('[{"job_key":"A","resume_fit":73}]')
    assert json.loads(run(tmp_path, *args))["jobs"][0]["judgment"]["resume_fit"] == 73
    jud.write_text('{"schema_version":2,"judgments":[]}')
    run(tmp_path, *args, expected=2)


def test_two_variants_same_prefix(tmp_path):
    run(tmp_path, "init", "--with-demo")
    original = tmp_path / "variants/us_variant.yaml"
    other = original.with_name("other.yaml")
    other.write_bytes(original.read_bytes())
    folder = tmp_path / "output"
    for path in (original, other):
        run(tmp_path, "build", "--variant", path, "--formats", "html",
            "--styles", "na_serif", "--lengths", "1page")
        latest = (folder / "qa_report.json").read_bytes()
        archives = list(folder.glob("qa_report.*.json"))
        if path == original:
            assert len(archives) == 1
            first, saved = archives[0], latest
        else:
            assert len(archives) == 2
            assert first.read_bytes() == saved
            assert next(p for p in archives if p != first).read_bytes() == latest
