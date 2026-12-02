# people.json

`people.json` is your reading of the source: everyone on the chart, once, and who they report
to. It's the only thing the layout needs, whatever the people came from: an HR tool's export, a
spreadsheet, an MCP server or a pasted list. The script checks it and fails with every problem it
finds, each with what to do.

```json
{
  "source": {"name": "Rippling", "as_of": "2026-12-02"},
  "people": {
    "ada.park@acme.example":  {"name": "Ada Park", "title": "Chief Executive Officer", "manager": null,
                               "department": "Executive"},
    "ben.ortiz@acme.example": {"name": "Ben Ortiz", "title": "VP Engineering",
                               "manager": "ada.park@acme.example", "department": "Engineering"},
    "cleo.sato@acme.example": {"name": "Cleo Sato", "title": "Brand Designer",
                               "manager": "ben.ortiz@acme.example", "department": "Design",
                               "type": "contractor"},
    "open-staff-eng":         {"name": "Open role", "title": "Staff Engineer",
                               "manager": "ben.ortiz@acme.example", "department": "Engineering",
                               "vacant": true}
  }
}
```

- **source**: where the people came from. `name` is the tool or file (`Rippling`,
  `acme-people.csv`), and `as_of` the date the data is from (`YYYY-MM-DD`), only if the user
  or the source says it: an export doesn't. The board credits both.
- **people**: one entry per person, keyed by an id. Use the source's own id for a person: their
  work email when there is one, else the tool's employee id. Never make one up from a name when
  the source has ids; names repeat. Each entry has:
  - `name`: the name to show. Required.
  - `title`: their job title.
  - `manager`: the id of the person they report to, or `null` for the top of the chart. It must
    be the id of someone in `people`, not a name.
  - `department`: their team or department, as the source names it. Cards are coloured by it.
  - `location`: where they work (`London`, `Remote`).
  - `type`: `employee` (the default) or `contractor`. Contractors' cards are dashed.
  - `vacant`: `true` for an open role, a seat with nobody in it yet. Its `name` is what the card
    says (`Open role`, `Hiring`).
  - `url`: their page in the source (`https://...`); their name on the card links to it.
  - `photo`: the address of their photo (`https://...`), a picture anyone with the link can
    open: Whimsical fetches it once and keeps a copy on the board. When anyone has a photo,
    every card gets one: theirs, or their initials in a circle.

Nothing else goes in a person's entry: the script refuses any other field. An org chart is shown
to people who shouldn't see pay, personal emails, home addresses, birth dates or performance
data, so they never go in the file, even when the export has them.

## The checks

`orgchart.py check people.json` fails on:

- a field that isn't one of the above, or a person with no `name`;
- a `manager` that isn't the id of anyone in `people`;
- someone who is their own manager;
- a loop, people who end up reporting to each other (A reports to B, B to C, C to A).

It also says when more than one person reports to nobody. That's right for co-founders or a
company split in two, but usually it means the export left out someone's manager. When an export
was cut down by the permissions of whoever ran it, the people at the top of what's left report to
someone who isn't there: give them `"manager": null`, and say so in the report.
