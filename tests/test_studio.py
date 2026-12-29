"""End-to-end tests use only the packaged fictional fixtures and an isolated browser."""
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile
from xml.etree import ElementTree

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import resume_studio_cli as cli
from resume_data import assemble_resume, md_to_html, resolve_palette, split_bold_runs
from lint_resume import lint_text_guardrails


def run(work, *args):
    return subprocess.run([sys.executable, str(ROOT / "scripts/resume_studio_cli.py"),
                           "--data-dir", str(work), *args], cwd=work.parent, timeout=450,
                          capture_output=True, encoding="utf-8", check=True).stdout


@pytest.fixture
def work(tmp_path):
    path = tmp_path / "测试 workspace #1"
    run(path, "init", "--with-demo")
    return path


def test_formats_and_lint():
    assert md_to_html("<a> **5**") == '&lt;a&gt; <strong class="metric">5</strong>'
    assert split_bold_runs("A**B**C") == [("A", False), ("B", True), ("C", False)]
    with pytest.raises(ValueError):
        resolve_palette("kr_toss", "missing")
    rules = {"forbidden_terms": ["虚构", "AI"], "required_terms_1page": ["成果"]}
    assert not lint_text_guardrails("TRAIN 成\n果", rules, "1page")
    assert len(lint_text_guardrails("AI 虚\n构", rules, "1page")) == 3


def test_standalone_html(work, monkeypatch):
    monkeypatch.setenv("RESUME_STUDIO_BROWSER", str(work / "absent.exe"))
    path = work / "variants/demo_variant.yaml"
    data = yaml.safe_load(path.read_text("utf-8"))
    data.update(target_role="<demo>", show_kpis=False, spotlight_enabled=False)
    path.write_text(yaml.safe_dump(data), "utf-8")
    run(work, "init", "--with-demo")
    run(work, "build", "--variant", "variants/demo_variant.yaml", "--formats", "html",
        "--lengths", "1page", "--no-interview-card")
    assert not list((work / "output").glob("*.md"))
    for html in (work / "output/_html").glob("*.html"):
        assert "&lt;demo&gt;" in html.read_text("utf-8")
    with pytest.raises(FileNotFoundError):
        cli.find_browser()


@pytest.mark.parametrize("bad", ["../escape", "aux", "a:b", "x?", "file.", ""])
def test_invalid_stems(work, bad):
    path = work / "variants/demo_variant.yaml"
    data = yaml.safe_load(path.read_text("utf-8"))
    data["output_basename"] = bad
    path.write_text(yaml.safe_dump(data), "utf-8")
    with pytest.raises(ValueError, match="output_basename"):
        assemble_resume(path)


def test_job_radar_import(work):
    job = {"job_key": "Mock::42", "title": "模拟岗", "company": "Mock"}
    for key, value in {"nom": {"candidates": [job]}, "jud": {"judgments": [dict(job, resume_fit=80)]}}.items():
        (work / key).write_text(json.dumps(value), encoding="utf-8-sig")
    result = json.loads(run(work, "import-job-radar", "--nominations", str(work / "nom"),
                            "--judgments", str(work / "jud"), "--query", "42"))
    assert result["jobs"][0]["judgment"]["resume_fit"] == 80


@pytest.mark.parametrize("style", list(cli.STYLE_LABELS))
def test_build_both_lengths(work, style):
    run(work, "build", "--variant", "variants/demo_variant.yaml", "--styles", style,
        "--formats", "html", "pdf", "docx", "--interview-card")
    out = work / "output"
    rows = json.loads((out / "qa_report.json").read_text("utf-8"))
    assert len(rows) == 7 and all(row["passed"] for row in rows)
    for row in rows:
        file = out / row["file"]
        assert file.stat().st_size
        if row["format"] == "pdf":
            assert row["pages"] == row["expected_pages"] == len(row["previews"])
            assert not row["errors"]
            assert all(Path(p).read_bytes().startswith(b"\x89PNG") for p in row["previews"])
            text = Path(row["ats_txt"]).read_text("utf-8")
            assert "118%" in text and "健康度" in text
            assert sum(len(line.strip()) == 1 for line in text.splitlines()) < 15
        elif row["format"] == "docx":
            with ZipFile(file) as doc:
                assert doc.testzip() is None
                xml = ElementTree.fromstring(doc.read("word/document.xml"))
                assert "118%" in "".join(xml.itertext())
        elif row["format"] == "html":
            html = file.read_text("utf-8")
            assert "118%" in html and "{{" not in html
        else:
            assert "NDR 118%" in file.read_text("utf-8")
