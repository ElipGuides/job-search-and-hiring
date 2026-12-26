# Same résumé, different priorities

What changes when you decide you would prefer a role without direct reports?
Three fictional postings stay fixed. Only your preference changes. Working
fully remotely from Portugal remains essential in both versions.

From this folder, run these commands with Python 3.10 or newer. Everything
runs offline using the standard library.

```sh
python3 compare.py
python3 -m unittest -v
```

## Read the comparison

- **A** allows the work location. Managing analysts fits the earlier preference
  and differs from the later one. A preference is flexible.
- **B** fits the new preference. The word “remote” leaves permission to work
  from Portugal unresolved. Ask before assuming the location works.
- **C** requires weekly office attendance. That conflicts with the requirement
  in both versions. Coaching alone leaves direct reports unknown.

The résumé records past work. Mentoring cannot tell us whether you want to
manage people next. The script keeps the postings in their original order.

## Try a correction

Open `example.json`. Each bracketed ID in the output points to a source in
this file. The short excerpts are labeled by hand. The script compares
these annotations and does not interpret prose.

| Field | Question answered by the annotation |
| --- | --- |
| `remote.value` | Can I work fully remotely from Portugal? |
| `reports.value` | Will I manage direct reports? |

Use `true` for yes, `false` for no and `null` for unknown. Keep each excerpt,
annotation and follow-up question together.

In a practice copy, replace B1 with “Fully remote from Portugal is permitted.”
Set its value to `true` and remove its `ask` field. Run the comparison again.
Only B’s location should change from unknown to confirmed, and its question
should disappear. Run the tests on the original example.
