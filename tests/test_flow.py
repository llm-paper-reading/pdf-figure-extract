"""流程图资产：构建脚本可离线复现 docs/flow.svg。"""
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_build_flow_matches_committed_asset(tmp_path):
    out = tmp_path / "flow.svg"
    r = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "build_flow.py"), "--out", str(out)],
        capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr

    text = out.read_text(encoding="utf-8")
    ET.fromstring(text)
    assert out.read_bytes() == (ROOT / "docs" / "flow.svg").read_bytes(), \
        "docs/flow.svg 与 tools/build_flow.py 的输出不一致，请重新运行构建脚本"

    ids = re.findall(r'id="([^"]+)"', text)
    assert len(ids) == len(set(ids)), "内联多张 SVG 后出现重复 id"
