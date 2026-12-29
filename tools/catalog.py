"""Render and check the public directory without scanning private workspaces."""
import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START, END = "<!-- catalog:start -->", "<!-- catalog:end -->"
GITHUB = "https://github.com/DeepCloud-Yangrui/"


def validate(local, names):
    if len(names) != len(set(names)):
        raise ValueError("Duplicate Skill name in catalog")
    expected = set()
    for item in local:
        entry = ROOT / item["path"] / "SKILL.md"
        if not entry.resolve().is_relative_to(ROOT) or not entry.is_file():
            raise ValueError(f"Missing local entry: {entry}")
        text = entry.read_text(encoding="utf-8-sig").split("---", 2)
        if len(text) != 3 or not re.search(r"(?m)^name:\s*['\"]?" + re.escape(item["name"]) + r"['\"]?\s*$", text[1]):
            raise ValueError(f"Check name in {entry}")
        expected.add(entry.relative_to(ROOT).as_posix())
    if (ROOT / ".git").exists():
        files = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
        actual = {f for f in files if f.endswith("/SKILL.md")}
        if expected != actual:
            raise ValueError(f"Check tracked entries: {sorted(expected ^ actual)}")


def render(data):
    local = [s for s in data["skills"] if "repository" not in s]
    repos = [s for s in data["skills"] if "repository" in s]
    external = [name for row in data["external"] for name in row["skills"]]
    names = [s["name"] for s in data["skills"]] + external
    validate(local, names)
    lines = [f"**{len(names)} 个技能条目** · 本仓库 {len(local)} 个 · 其他项目 {len(repos)} 个 · 第三方参考 {len(external)} 个"]
    groups = {"独立项目": [s for s in repos if "path" not in s],
              "图文与实况照片": [s for s in repos if "path" in s]}
    for s in local:
        groups.setdefault(s["group"], []).append(s)
    for name, items in groups.items():
        lines += ["", "## " + name, "", "| 技能 | 调用名 | 适合做什么 |", "| --- | --- | --- |"]
        for item in items:
            if "repository" in item:
                link = GITHUB + item["repository"]
                if item.get("path"):
                    link += "/tree/main/" + item["path"]
            else:
                link = item["path"] + "/"
            lines.append(f'| [{item["title"]}]({link}) | `{item["name"]}` | {item["summary"]} |')
    lines += ["", "## 第三方参考", "", "以下项目请从上游获取。即梦链接指向产品官网，具体组件以其安装包为准。",
              "", "| 用途 | 来源 | 相关技能 |", "| --- | --- | --- |"]
    for row in data["external"]:
        url = row["source"]
        label = url.split("/")[3] if url.startswith("https://github.com/") else "即梦"
        source = f"[{label}]({url})" if url else "公开来源待核实"
        skills = ", ".join(f"`{s}`" for s in row["skills"])
        lines.append(f'| {row["area"]} | {source} | {skills} |')
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    path = ROOT / "README.md"
    old = path.read_text(encoding="utf-8")
    if old.count(START) != 1 or old.count(END) != 1 or old.index(START) > old.index(END):
        raise ValueError("README catalog markers are missing or ambiguous")
    new = old.split(START)[0] + START + "\n\n" + render(data) + "\n\n" + END + old.split(END)[1]
    if args.check and new != old:
        raise SystemExit("Run python tools/catalog.py to update README.md")
    if not args.check and old != new:
        path.write_text(new, encoding="utf-8", newline="\n")
    print("Catalog OK")


if __name__ == "__main__":
    main()
