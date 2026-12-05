"""Build or verify the portable references bundled with the Codex skill."""

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REFERENCES = ROOT / "skills" / "macos-liquid-glass" / "references"


def expected_files():
    files = {}
    for folder in ("steps", "reference", "templates"):
        for source in (ROOT / folder).rglob("*"):
            if source.is_file() and source.suffix in {".md", ".json"}:
                files[source.relative_to(ROOT)] = source.read_bytes()

    workflow = json.loads((ROOT / "workflow.json").read_bytes())
    workflow["entrypoint"] = "../SKILL.md"
    required_paths = [workflow["brief_template"], workflow["report_template"]]
    required_paths.extend(step["file"] for step in workflow["steps"])
    for path in required_paths:
        if Path(path) not in files:
            raise ValueError(f"Missing workflow resource: {path}")
    files[Path("workflow.json")] = (
        json.dumps(workflow, ensure_ascii=False, indent=2) + "\n"
    ).encode("utf-8")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write changed or missing references")
    args = parser.parse_args()
    expected = expected_files()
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
