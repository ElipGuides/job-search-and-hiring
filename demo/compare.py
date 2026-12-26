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
    sources = {resume["id"], must["id"], before["id"], after["id"]}
    for job in data["jobs"]:
        sources.update((job["remote"]["id"], job["reports"]["id"]))

    for job in data["jobs"]:
        remote, reports = job["remote"], job["reports"]
        location_fact = remote.get("confirmation", remote)
        if location_fact is not remote:
            if not isinstance(location_fact, dict):
                raise ValueError("A confirmation needs its own source and answer.")
            source_id, quote = location_fact.get("id"), location_fact.get("excerpt")
            if not isinstance(source_id, str) or not source_id.strip() or source_id in sources:
                raise ValueError("Give the new source a different ID.")
            if not isinstance(quote, str) or not quote.strip():
                raise ValueError("Include the employer’s reply.")
            if type(location_fact.get("value")) is not bool:
                raise ValueError("Use a yes or no answer for a confirmation.")
            sources.add(source_id)
        location = status(location_fact.get("value"), True, required=True)
        old = status(reports.get("value"), before["wants_reports"])
        new = status(reports.get("value"), after["wants_reports"])
        lines.extend([
            "",
            job["title"],
            f"  [{remote['id']}] {remote['excerpt']}",
            f"  [{reports['id']}] {reports['excerpt']}",
        ])
        if location_fact is not remote:
            lines.append(f"  Follow-up [{location_fact['id']}] {location_fact['excerpt']}")
        lines.extend([
            f"  Location [{must['id']}, {location_fact['id']}] {location} (both times)",
            f"  Management [{reports['id']}] [{before['id']}] {old} → [{after['id']}] {new}",
        ])
        for fact in (location_fact, reports):
            if fact.get("ask"):
                lines.append(f"  Ask [{fact['id']}] {fact['ask']}")
    return "\n".join(lines)


if __name__ == "__main__":
    source = Path(__file__).with_name("example.json")
    print(compare(json.loads(source.read_text(encoding="utf-8"))))
