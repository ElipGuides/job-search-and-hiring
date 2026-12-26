"""Compare annotated job excerpts with a candidate's stated preferences."""

import json
from pathlib import Path


def status(value, wanted, *, required=False):
    """Unknown evidence stays unknown, even when the desired answer is no."""
    if type(wanted) is not bool:
        raise ValueError("A preference must be true or false.")
    if value is None:
        return "Unknown"
    if type(value) is not bool:
        raise ValueError("Use true, false or null for each job fact.")
    if value == wanted:
        return "Meets requirement" if required else "Matches preference"
    return "Conflict" if required else "Different from preference"


def compare(data):
    resume, must = data["resume"], data["must"]
    before, after = data["preference"]
    lines = [
        f"Résumé [{resume['id']}] {resume['excerpt']}",
        f"Required [{must['id']}] {must['text']}",
        f"Before   [{before['id']}] {before['text']}",
        f"After    [{after['id']}] {after['text']}",
    ]
    for job in data["jobs"]:
        remote, reports = job["remote"], job["reports"]
        location = status(remote.get("value"), True, required=True)
        old = status(reports.get("value"), before["wants_reports"])
        new = status(reports.get("value"), after["wants_reports"])
        lines.extend([
            "",
            job["title"],
            f"  [{remote['id']}] {remote['excerpt']}",
            f"  [{reports['id']}] {reports['excerpt']}",
            f"  Location [{must['id']}, {remote['id']}] {location} (both times)",
            f"  Management [{reports['id']}] [{before['id']}] {old} → [{after['id']}] {new}",
        ])
        for fact in (remote, reports):
            if fact.get("ask"):
                lines.append(f"  Ask [{fact['id']}] {fact['ask']}")
    return "\n".join(lines)


if __name__ == "__main__":
    source = Path(__file__).with_name("example.json")
    print(compare(json.loads(source.read_text(encoding="utf-8"))))
