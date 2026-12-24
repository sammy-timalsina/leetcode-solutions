"""Rebuild the problem index in README.md from the header of each solution file."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
START, END = "<!-- index:start -->", "<!-- index:end -->"

SECTIONS = {
    "algorithms": ("Algorithms", ".cs", "//", {
        "arrays-and-hashing": "Arrays and hashing",
        "two-pointers": "Two pointers",
        "sliding-window": "Sliding window",
        "stack": "Stack",
        "binary-search": "Binary search",
        "linked-list": "Linked list",
        "trees": "Trees",
        "tries": "Tries",
        "heap": "Heap",
        "backtracking": "Backtracking",
        "graphs": "Graphs",
        "dynamic-programming": "Dynamic programming",
        "greedy": "Greedy",
        "intervals": "Intervals",
        "math": "Math",
        "bit-manipulation": "Bit manipulation",
    }),
    "databases": ("Databases", ".sql", "--", {
        "select": "Select and filter",
        "joins": "Joins",
        "aggregation": "Aggregation",
        "subqueries": "Subqueries and CTEs",
        "window-functions": "Window functions",
        "strings-and-dates": "Strings and dates",
    }),
}


def read_header(path, comment):
    """Return the header fields of one solution file."""
    lines = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.startswith(comment):
            break
        lines.append(line[len(comment):].strip())

    title = re.fullmatch(r"(\d+)\. (.+)", lines[0]) if lines else None
    fields = dict(re.findall(r"^(\w+):[ \t]*(.*)$", "\n".join(lines[1:]), re.M))
    if not title or not fields.get("Link"):
        raise ValueError("header needs '1. Problem Title' and 'Link:'")
    if fields.get("Difficulty") not in ("Easy", "Medium", "Hard"):
        raise ValueError("'Difficulty:' must be Easy, Medium or Hard")
    return {**fields, "Number": int(title[1]), "Title": title[2]}


def build_index():
    out, errors = [], []
    for folder, (heading, extension, comment, topics) in SECTIONS.items():
        problems = {topic: [] for topic in topics}
        for path in sorted((ROOT / folder).rglob(f"*{extension}")):
            name = path.relative_to(ROOT).as_posix()
            topic = path.parent.name
            if topic not in topics or path.parent.parent != ROOT / folder:
                errors.append(f"{name}: unknown topic folder")
                continue
            try:
                problems[topic].append({**read_header(path, comment), "Path": name})
            except ValueError as error:
                errors.append(f"{name}: {error}")

        out += [f"## {heading}", "", "| Topic | Problems |", "|---|---|"]
        for topic, label in topics.items():
            count = len(problems[topic])
            anchor = label.lower().replace(" ", "-")
            out.append(f"| {f'[{label}](#{anchor})' if count else label} | {count} |")

        has_complexity = folder == "algorithms"
        for topic, label in topics.items():
            if not problems[topic]:
                continue
            columns = ["#", "Problem", "Difficulty"]
            columns += ["Time", "Space"] if has_complexity else []
            columns += ["Solution", "Video"]
            out += ["", f"### {label}", "", f"| {' | '.join(columns)} |", "|---" * len(columns) + "|"]
            for p in sorted(problems[topic], key=lambda p: p["Number"]):
                row = [str(p["Number"]), f"[{p['Title']}]({p['Link']})", p["Difficulty"]]
                row += [p.get("Time", ""), p.get("Space", "")] if has_complexity else []
                row += [f"[Code]({p['Path']})", f"[Watch]({p['Video']})" if p.get("Video") else ""]
                out.append(f"| {' | '.join(row)} |")
        out.append("")

    if errors:
        sys.exit("\n".join(errors))
    return "\n".join(out).strip()


def main():
    text = README.read_text(encoding="utf-8")
    before, rest = text.split(START, 1)
    after = rest.split(END, 1)[1]
    README.write_text(f"{before}{START}\n{build_index()}\n{END}{after}", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
