"""Command line: run design checks on a project YAML and write the report.

    roadway-check examples/sample_project.yaml --out report.md [--json report.json] [--landxml out.xml]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .project import load_project


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="roadway-check", description=__doc__.split("\n")[1])
    ap.add_argument("project", help="project YAML file")
    ap.add_argument("--out", help="write Markdown report here (default: stdout)")
    ap.add_argument("--json", help="also write the report as JSON")
    ap.add_argument("--landxml", help="also export the alignment(s) as LandXML 1.2")
    args = ap.parse_args(argv)

    proj = load_project(args.project)
    report = proj.run()
    md = report.to_markdown()
    if args.out:
        Path(args.out).write_text(md)
    else:
        sys.stdout.write(md + "\n")
    if args.json:
        Path(args.json).write_text(json.dumps(report.to_dict(), indent=2))
    if args.landxml:
        from .export.landxml import to_landxml

        Path(args.landxml).write_text(to_landxml(proj.horizontal, proj.vertical, project_name=proj.name))
    return 0 if report.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
