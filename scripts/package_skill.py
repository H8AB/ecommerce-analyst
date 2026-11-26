#!/usr/bin/env python3
"""Create product-specific skill ZIPs from the shared source directory."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FILES = ("SKILL.md", "LICENSE", "references", "scripts", "examples")
WORKBUDDY = '''---
name: ecommerce-analyst
display_name: Ecommerce Analyst
display_name_en: Ecommerce Analyst
display_name_zh: 电商分析师
description: Analyze marketplace, site, category, and internal operating data into a traceable HTML decision report.
description_zh: 结合外部市场与内部经营数据，诊断机会和问题并提出可验证的行动。
description_en: Analyze marketplace and internal operating data into a traceable HTML decision report.
version: 0.2.0
author: Ecommerce Analyst Contributors
examples_zh:
  - "分析两个站点的品类经营变化，给出下一步行动"
examples_en:
  - "Compare two marketplace sites and recommend the next operating test"
---'''


def package(target):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp) / ROOT.name
        folder.mkdir()
        for name in FILES:
            source = ROOT / name
            if source.is_dir():
                shutil.copytree(source, folder / name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            else:
                shutil.copy2(source, folder / name)
        if target == "workbuddy":
            source = (folder / "SKILL.md").read_text(encoding="utf-8")
            body = source.split("---", 2)[2]
            (folder / "SKILL.md").write_text(WORKBUDDY + body, encoding="utf-8")
        output_dir = ROOT / "dist"
        output_dir.mkdir(exist_ok=True)
        output = output_dir / f"{ROOT.name}-{target}.zip"
        with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for file in folder.rglob("*"):
                if file.is_file():
                    archive.write(file, file.relative_to(Path(tmp)))
        print(output)


if __name__ == "__main__":
    for target in ("claude", "workbuddy"):
        package(target)
