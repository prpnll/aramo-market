"""Prints rows per intent source; exit 1 if any listed source has none."""
import json
import os
import sys

SOURCES = ["transcript", "SOP", "notion-strategy", "notion-audit-mem", "notion-prompts",
           "notion-site-review", "memory:site-is-a-goal", "memory:setup-state",
           "CLAUDE.md", "goals.md", "context.md", "systems.md", "migration.md",
           "connectors.md", "SETUP-STEPS.md"]


def main(path):
    rows = json.load(open(path, encoding="utf-8"))
    counts = {s: 0 for s in SOURCES}
    for r in rows:
        for d in {s["doc"] for s in r["sources"]}:
            counts[d] = counts.get(d, 0) + 1
    for s, n in counts.items():
        print(f"{n:4d}  {s}")
    print(f"{len(rows):4d}  rows total")
    missing = [s for s in SOURCES if counts[s] == 0]
    unknown = [s for s in counts if s not in SOURCES]
    if unknown:
        print("unknown source keys:", unknown)
    return 1 if missing or unknown else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else
                  os.path.join(os.path.dirname(__file__), "statements.json")))
