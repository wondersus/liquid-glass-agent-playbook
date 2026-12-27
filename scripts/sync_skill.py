"""Build or verify the portable references bundled with the Codex skill."""

import argparse
import json
from pathlib import Path
import platform
import re
import subprocess
import tempfile
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
REFERENCES = ROOT / "skills" / "macos-liquid-glass" / "references"


def check_steps(steps, report):
    if [s["id"] for s in steps] != [s["id"] for s in report["steps"]]:
        raise ValueError("Workflow and acceptance report must have the same ordered step IDs")
    seen = set()
    for step, row in zip(steps, report["steps"]):
        key = step["id"]
        if key in seen or not seen.issuperset(step["depends_on"]):
            raise ValueError(f"Duplicate ID or missing prior dependency at step {key}")
        seen.add(key)
        if sorted(step["evidence"]) != sorted(row["evidence"]):
            raise ValueError(f"Acceptance evidence keys differ at step {key}")


def check_links(files):
    skill = REFERENCES.parent
    documents = {REFERENCES / path: data for path, data in files.items()}
    entry = skill / "SKILL.md"
    documents[entry] = entry.read_bytes()
    for path, data in documents.items():
        if path.suffix != ".md":
            continue
        for link in re.findall(r"\]\(([^)\s]+)\)", data.decode("utf-8")):
            url = urlsplit(link)
            if url.scheme or url.netloc or not url.path:
                continue
            target = (path.parent / unquote(url.path)).resolve()
            if target in documents:
                continue
            if target.is_relative_to(skill) and not target.is_relative_to(REFERENCES) and target.is_file():
                continue
            raise ValueError(f"Unresolved skill link in {path.relative_to(skill)}: {link}")


def check_swift(files, name):
    sdk = ["xcrun", "--sdk", name]
    version = subprocess.check_output(sdk + ["--show-sdk-version"], text=True).strip()
    count = 0
    with tempfile.TemporaryDirectory() as directory:
        for path, data in sorted(files.items()):
            if path.suffix != ".md" or path.parts[0] not in {"steps", "reference"}:
                continue
            blocks = re.findall(r"^```swift\s*\n(.*?)^```\s*$", data.decode("utf-8"), re.M | re.S)
            required = re.search(rb"^<!-- min-macos-sdk: (\d+) -->$", data, re.M)
            if required and int(version.split(".")[0]) < int(required[1]):
                print(f"Skipped {len(blocks)} Swift examples in {path} (requires SDK {int(required[1])}+).")
                continue
            for index, code in enumerate(blocks, 1):
                source = Path(directory) / f"{path.stem}-{index}.swift"
                source.write_text(code, encoding="utf-8")
                for minimum in ("12.0", version):
                    target = f"{platform.machine()}-apple-macosx{minimum}"
                    subprocess.run(sdk + ["swiftc", "-swift-version", "6", "-parse-as-library",
                                          "-warnings-as-errors", "-typecheck", "-target", target,
                                          str(source)], check=True)
                count += 1
    if not count:
        raise ValueError("No Swift examples found")
    print(f"{count} Swift examples type-checked for macOS 12.0 and {version} with SDK {version}.")


def expected_files():
    files = {}
    for folder in ("steps", "reference", "templates"):
        for source in (ROOT / folder).rglob("*"):
            if source.is_file() and source.suffix in {".md", ".json"}:
                files[source.relative_to(ROOT)] = source.read_bytes()

    workflow = json.loads((ROOT / "workflow.json").read_bytes())
    workflow["entrypoint"] = "../SKILL.md"
    required_paths = [workflow["brief_template"], workflow["report_template"]]
    if "retrofit_guide" in workflow:
        required_paths.append(workflow["retrofit_guide"])
    required_paths.extend(step["file"] for step in workflow["steps"])
    for path in required_paths:
        if Path(path) not in files:
            raise ValueError(f"Missing workflow resource: {path}")
    check_steps(workflow["steps"], json.loads(files[Path(workflow["report_template"])]))
    files[Path("workflow.json")] = (
        json.dumps(workflow, ensure_ascii=False, indent=2) + "\n"
    ).encode("utf-8")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write changed or missing references")
    parser.add_argument("--check-swift", action="store_true", help="type-check Swift examples on macOS")
    parser.add_argument("--sdk", default="macosx", help="SDK name or path for --check-swift")
    args = parser.parse_args()
    expected = expected_files()
    check_links(expected)
    if args.check_swift:
        check_swift(expected, args.sdk)
    existing = {
        path.relative_to(REFERENCES) for path in REFERENCES.rglob("*")
        if path.is_file() and path.name != ".DS_Store"
    }
    problems = []
    for relative, content in sorted(expected.items()):
        target = REFERENCES / relative
        if target.is_file() and target.read_bytes() == content:
            continue
        if args.write:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        else:
            problems.append(f"Missing or outdated: {relative}")

    for stale in sorted(existing - expected.keys()):
        problems.append(f"Review obsolete packaged file: {stale}")
    if problems:
        raise SystemExit("\n".join(problems))
    print(f"{len(expected)} packaged resources match the playbook.")


if __name__ == "__main__":
    main()
