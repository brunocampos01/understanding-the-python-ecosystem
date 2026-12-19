"""Synchronize the Course's Outdated Translations issue from the build report."""

import argparse
import json
import subprocess
from pathlib import Path
from urllib.parse import quote


TITLE = "Outdated Translations"
MARKER = "<!-- course-outdated-translations -->"
REPO = "brunocampos01/understanding-the-python-ecosystem"


def gh(*args):
    return subprocess.check_output(["gh", *args], text=True, encoding="utf-8").strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--repo", default=REPO)
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    translations = sorted({
        (entry["language"], entry["path"]) for entry in report
        if entry["code"] == "outdated-translation"
    })
    lines = [MARKER, "", "These Translations have changed Originals.", ""]
    for language, path in translations:
        original = quote(f"course/pt-BR/{path}")
        translation = quote(f"course/{language}/{path}")
        url = f"https://github.com/{args.repo}/blob/main"
        lines.append(f"- [{language} / {path}]({url}/{translation}) · [Original]({url}/{original})")
    body = "\n".join(lines)
    if not args.apply:
        print(body if translations else "No outdated translations. Close the tracking issue if open.")
        return

    issues = json.loads(gh("issue", "list", "--repo", args.repo, "--state", "open",
                           "--search", f'"{TITLE}" in:title', "--json", "number,title,body"))
    tracking = [issue for issue in issues if issue["title"] == TITLE and MARKER in issue["body"]]
    if len(tracking) > 1:
        raise RuntimeError("More than one open translation tracking issue exists.")
    if not translations:
        if tracking:
            gh("issue", "close", str(tracking[0]["number"]), "--repo", args.repo)
    elif not tracking:
        gh("issue", "create", "--repo", args.repo, "--title", TITLE, "--body", body)
    elif tracking[0]["body"].strip() != body.strip():
        gh("issue", "edit", str(tracking[0]["number"]), "--repo", args.repo, "--body", body)


if __name__ == "__main__":
    main()
