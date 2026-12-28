# From a GetReqs spec to a solution review

Use this file-based workflow with a GetReqs version that offers **Download portable spec JSON**
and **Import JSON (Optional)**. It works without linking accounts. The agent drafts
the report and the builder decides what to submit.

1. Download the JSON for the current project. Check its visibility, title,
   requirement IDs and order. Keep private material out of external tools
   and monitored chats unless the owner has authorized that use.
2. Ask your agent to compare the requirements with test evidence. If you
   already use Intention Ally, inspect any relevant findings against the
   original messages. A finding can point to a missed constraint. Passing a
   test requires separate evidence.
3. Ask for a draft using the [coverage instructions](../skills/intention-ally/SKILL.md#review-a-getreqs-spec-and-return-coverage).
   This is an agent-assisted handoff. The desktop app does not sync projects
   or automatically certify a solution.
4. Open the matching proposal form, import the JSON, check the matched count
   and compare every row before submitting. If the spec changed, download it
   again. A key like `REQ-1` can now point to a different criterion.

## Example

For an offline checker with two criteria, the builder verified one and has
yet to test the other. Replace the example IDs, keys and titles with those
from your current export. Keep sensitive evidence in your own workspace.

```json
{
  "schemaVersion": "getreqs.coverage.v1",
  "responses": [
    {
      "requirementItemId": "example-offline",
      "requirement": "REQ-1",
      "title": "Run offline",
      "status": "MET",
      "notes": "The sample suite passed with networking disabled."
    },
    {
      "requirementItemId": "example-export",
      "requirement": "REQ-2",
      "title": "Export a report",
      "status": "PROPOSED",
      "notes": "The export still needs a round-trip test."
    }
  ]
}
```

A blank report should begin with every row marked `PROPOSED`. Check any
pre-filled values before using a template. Use `PARTIAL` to describe work
that meets only part of the criterion.
