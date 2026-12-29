"""Fail closed on unreviewed release files without opening private workspaces."""
import hashlib
from pathlib import Path
import re
import stat
import unicodedata

from resume_data import read_yaml

ROOT = Path(__file__).resolve().parents[1]
IDENTITIES = {
    "demo": "示例候选人",
    "us": "Sample Candidate",
    "br": "Perfil Exemplo",
    "jp": "応募者見本",
    "kr": "예시 지원자",
}
# Only reviewed renders are eligible for distribution, including their metadata.
PREVIEWS = {
    "docs/previews/tech_minimal.png": "200ebf71714d9ee665b469da70159d14275d7640c1a5920f9668226d0912dda2",
    "docs/previews/data_dashboard.png": "08b015b72416203ea509986241e479eee43ae9298cff82826f8e520da5032d1a",
    "docs/previews/jp_shokumu.png": "2c745dc16713be7b9aba7c4cee0e403bd4fdee3baa1ea3a91ddbd74c94b15f42",
    "docs/previews/kr_toss.png": "c8e5b2b0b1976d8e9ea67604900fd432afbab70d59d4e0ad54f68f45fc0db0fa",
    "docs/previews/na_serif.png": "ebcaa7f4909b09c1adf73b9559dc2bbb3e83d45ad0c9b318e5031780f1205cb2",
    "docs/previews/interview_card.png": "488e9b02076a01d3decb06b3436c225cf43ecefd9b6d91433e82166a79feab9f"
}
FILES = (
    ".gitignore", ".gitattributes", "LICENSE", "CONTRIBUTING.md", "SKILL.md",
    "requirements.txt", ".github/workflows/ci.yml", "docs/previews/README.md",
    *(f"README{suffix}.md" for suffix in ("", ".zh-CN", ".ja", ".ko", ".pt-BR", ".es")),
    "references/schema-reference.md", "references/hr-audit-rubric.md",
    *(f"examples/{code}_{kind}.yaml" for code in IDENTITIES for kind in ("profile", "variant")),
    "scripts/resume_data.py", "scripts/resume_studio_cli.py", "scripts/export_docx.py",
    "scripts/interview_prep.py", "scripts/lint_resume.py", "scripts/privacy_check.py",
    "tests/test_radar_contract.py", "tests/test_studio.py", "tests/test_privacy.py", "tests/test_release.py",
    "templates/interview_card.html.j2",
    *(f"templates/{style}/resume.html.j2" for style in (
        "tech_minimal", "data_dashboard", "jp_shokumu", "kr_toss", "na_serif")),
    *PREVIEWS,
)
PATTERNS = {
    "email": r"[\w.+%-]+@[\w.-]+\.[a-z]{2,}",
    "mobile": r"(?<!\d)(?:\+?86[ .-]?)?1[3-9]\d[ .-]?\d{4}[ .-]?\d{4}(?!\d)",
    "international": r"(?<!\w)\+\d{1,3}(?:[ ().-]*\d){8,14}(?!\d)",
    "phone": r"(?<!\d)\(?\d{2,4}\)?[ .-]\d{3,5}[ .-]\d{4}(?!\d)",
    "identity": r"(?<!\d)\d{6}(?:19|20)\d{9}[\dx](?!\w)",
    "local path": r"(?:[a-z]:[\\/]+users[\\/]+|/(?:home|users)/)[^/\\\s]+",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "credential": r"\b(?:gh[pousr]_|github_pat_|glpat-|xox[baprs]-|sk-|AIza|AKIA|ASIA|hf_)[\w-]{14,}",
    "jwt": r"\beyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]{8,}",
    "assignment": r"""(?:api[_-]?key|password|secret|(?:access[_-]?)?token|authorization)["']?\s*[:=]\s*["']?[a-z0-9_./+-]{8,}""",
    "bearer": r"\bbearer\s+[\w.+/-]{12,}",
    "named contact": r"""(?:^|[|{,\s])["']?(?:姓名|联系人|氏名|성명|이름|nome|nombre|full[_ ]name|candidate_name|phone|email)["']?\s*[:=]\s*["']?[\w@.+-]{2,}""",
}


def findings(text):
    text = unicodedata.normalize("NFKC", text)
    return [label for label, pattern in PATTERNS.items() if re.search(pattern, text, re.I | re.M)]


def inventory(root):
    """Walk only known source directories. Never follow links or enter unknown directories."""
    expected = set(FILES)
    folders = {p.as_posix() for f in FILES for p in Path(f).parents}
    pending = [root]
    while pending:
        for child in pending.pop().iterdir():
            rel = child.relative_to(root).as_posix()
            if rel in (".git", ".venv", ".pytest_cache") or child.name == "__pycache__":
                continue
            attrs = child.lstat()
            if stat.S_ISLNK(attrs.st_mode) or getattr(attrs, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                yield rel, "redirected"
            elif rel in folders and stat.S_ISDIR(attrs.st_mode):
                pending.append(child)
            elif rel in expected and stat.S_ISREG(attrs.st_mode) and attrs.st_nlink == 1:
                expected.remove(rel)
                yield rel, None
            else:
                yield rel, "unreviewed path"
    for rel in sorted(expected):
        yield rel, "missing"


def verify_text(path, rel):
    text = path.read_text(encoding="utf-8-sig")
    if rel.startswith("examples/"):
        data = read_yaml(path)
        code = path.name.split("_")[0]
        if not isinstance(data, dict):
            yield "invalid fixture"
        elif rel.endswith("_profile.yaml"):
            person = data.get("person")
            if (not isinstance(person, dict) or person.get("name") != IDENTITIES[code]
                    or any(person.get(k) for k in ("phone", "email", "website", "age"))):
                yield "unexpected demo identity"
        elif "person" in data or data.get("profile") != f"{code}_profile.yaml":
            yield "unexpected demo profile"
    if rel.endswith((".yaml", ".md")):
        allowed = set()
        if rel.endswith("_profile.yaml"):
            allowed.add(IDENTITIES[path.name.split("_")[0]])
        if rel == "references/schema-reference.md":
            allowed.add(IDENTITIES["demo"])
        if rel == "SKILL.md":
            allowed.add("resume-studio")
        names = re.findall(r"""(?im)^\s*["']?name["']?\s*:\s*(.+)$""", text)
        if any(value.strip().strip("\"'") not in allowed for value in names) or len(names) > len(allowed):
            yield "unexpected name"
    yield from findings(text)


def check(root=ROOT):
    failures = []
    for rel, issue in inventory(root):
        if issue:
            failures.append((rel, issue))
            continue
        path = root / rel
        try:
            if rel in PREVIEWS:
                if hashlib.sha256(path.read_bytes()).hexdigest() != PREVIEWS[rel]:
                    failures.append((rel, "unreviewed preview"))
            else:
                failures.extend((rel, label) for label in verify_text(path, rel))
        except (OSError, ValueError):
            failures.append((rel, "invalid or unreadable file"))
    for rel, label in failures:
        print(f"{rel if rel in FILES else '<unlisted>'} [{label}]")
    print(f"release files={len(FILES)} findings={len(failures)}")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(check())
