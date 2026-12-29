from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from privacy_check import check, findings


def test_distribution():
    assert check() == 0


def test_rules():
    for sample in ["demo" + "@example.invalid", "13" + "9" + "0" * 8, "ghp_" + "x" * 26,
                   "api_key=" + "dummy" * 4, "姓名" + "：测试样本", "C:/" + "Users/mock/profile"]:
        assert findings(sample)
