"""Checks use only synthetic mutations of the reviewed examples."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import privacy_check as privacy
from lint_resume import lint_text_guardrails
from resume_data import assemble_resume, read_yaml
from resume_studio_cli import render_html


@pytest.fixture
def release(tmp_path):
    for rel in privacy.FILES:
        target = tmp_path / rel
        target.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(ROOT / rel, target)
    return tmp_path


@pytest.mark.parametrize("rel", [
    "README.es.md", ".github/workflows/ci.yml", "CONTRIBUTING.md", "LICENSE",
    "docs/previews/README.md", "examples/kr_variant.yaml", "tests/test_studio.py",
])
def test_private_addition(release, rel, capsys):
    with (release / rel).open("a", encoding="utf-8") as stream:
        stream.write("\n# " + "fiction" + "@example.invalid\n")
    assert privacy.check(release) == 1
    output = capsys.readouterr().out
    assert f"{rel} [email]" in output and "fiction" not in output


def test_replaced_identity(release):
    path = release / "examples/jp_profile.yaml"
    path.write_text(path.read_text("utf-8").replace("応募者見本", "OTHER_FIXTURE"), "utf-8")
    assert privacy.check(release) == 1


def test_changed_pixels(release):
    with (release / "docs/previews/kr_toss.png").open("ab") as stream:
        stream.write(b"test")
    assert privacy.check(release) == 1


def test_unknown_paths_are_never_opened(release, monkeypatch):
    unexpected = release / "docs" / "unknown.md"
    unexpected.touch()
    original = Path.read_text

    def guarded(path, *args, **kwargs):
        assert path != unexpected
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", guarded)
    assert privacy.check(release) == 1


@pytest.mark.parametrize(("code", "style", "heading"), [
    ("br", "data_dashboard", "Experiência profissional"),
    ("demo", "tech_minimal", "核心工作经历"),
    ("kr", "kr_toss", "경력 사항"),
    ("jp", "jp_shokumu", "職務経歴書"),
    ("us", "na_serif", "Experience"),
])
def test_localized_showcase(tmp_path, code, style, heading):
    data = assemble_resume(ROOT / f"examples/{code}_variant.yaml", "1page")
    html = render_html(data, style, "auto", 1, "", tmp_path / "out.html").read_text("utf-8")
    assert heading in html and f'lang="{data["locale"]}"' in html
    assert privacy.IDENTITIES[code] in html
    assert not privacy.findings(html)
    if code == "br":
        assert len(data["summary"]) == 4


def test_duplicate_mapping(tmp_path):
    path = tmp_path / "duplicate.yaml"
    path.write_text("body: first\nbody: second\n", encoding="utf-8-sig")
    with pytest.raises(ValueError, match="duplicate key"):
        read_yaml(path)


def test_stale_reference(release):
    path = release / "examples/us_variant.yaml"
    data = read_yaml(path)
    data["one_page_role_bullets"]["lead"] = ["unlisted"]
    path.write_text(yaml.safe_dump(data), "utf-8")
    with pytest.raises(ValueError, match="bullet id"):
        assemble_resume(path, "1page")


def test_lint_wrapped_phrase():
    rules = {"forbidden_terms": ["Example Claim"]}
    assert lint_text_guardrails("EXAMPLE\nclaim", rules, "2page")
    assert not lint_text_guardrails("example claimant", rules, "2page")


def test_reject_internal_data():
    cmd = [sys.executable, str(ROOT / "scripts/resume_studio_cli.py"),
           "--data-dir", str(ROOT / "internal"), "init"]
    result = subprocess.run(cmd, capture_output=True)
    assert result.returncode == 2 and b"outside" in result.stderr


def test_rehearsal_print(tmp_path):
    cli = [sys.executable, str(ROOT / "scripts/resume_studio_cli.py"), "--data-dir", str(tmp_path)]
    subprocess.run([*cli, "init", "--with-demo"], check=True)
    subprocess.run([*cli, "build", "--variant", "variants/us_variant.yaml", "--formats", "html",
                    "--styles", "na_serif", "--lengths", "1page", "--card-pdf"], check=True, timeout=120)
    out = tmp_path / "output"
    report = json.loads((out / "qa_report.json").read_text("utf-8"))
    card = next(row for row in report if row["format"] == "card_pdf")
    assert card["pages"] == 1 and Path(card["previews"][0]).is_file()
    assert "12,400" in (out / "Sample_Analytics_interview.md").read_text("utf-8")
