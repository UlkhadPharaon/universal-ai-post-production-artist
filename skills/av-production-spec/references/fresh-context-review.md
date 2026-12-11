# Running a fresh-context review loop on Hermes

The value of this loop is that the reviewers did not see you write the document. Preserve that, or the review is
theatre.

## Dispatch

One persona per `delegate_task` child, all in a single call so they run in parallel. Each child gets:

- the persona file path, to read and adopt **first**;
- the standard to review against (a custom one when the shipped standards come from another domain);
- the evidence brief (measured facts, file paths) — reviewers must not invent hardware or capability claims;
- the target document paths and the exact report path to write to;
- the output contract: `BLOCKER | location | quoted claim | why it fails | fix`, plus MAJOR and NIT bands, a minimum
  count, and the explicit line that **agreeing with the author is a failed review**.

Keep each report on disk and return ≤12 lines. Parsing findings out of files costs far less context than five 40 KB
reports pasted back. Pass each child an `output_schema` with a couple of shallow fields (`report_path`, `summary`,
`blockers`) so the return is machine-checkable without constraining the report itself.

## Custom personas and standards are supported

Reviewer and standard names resolve to the plugin's own `agents/` and `resources/document_standards/`; a name
containing a slash is treated as a path and read directly. A domain review therefore needs no new plugin machinery:
write the persona and the domain standard into the project and pass their paths. A software-engineering standard
applied to a film yields findings about error handling in a document about lens choice — author the domain standard
instead (one checklist of binary criteria: carrier facts, story structure, continuity, fidelity, feasibility, audio,
acceptance, honesty).

## The stale-read trap

Children start when dispatched and read files over minutes. If you keep editing the document, **some reviewers will
review a version you already fixed**, and their strongest findings will describe defects that no longer exist.

- Note document mtimes at dispatch and again at consolidation.
- Before accepting any finding, read the current file for the quoted claim. A quote no longer present is a stale
  finding: mark it `REFUTED — STALE` with the mtime evidence.
- Be equally explicit the other way: if a finding arrived after you fixed it, say so, rather than letting the review
  appear to have caught nothing.

## Verify, then publish the refutations

Reviewers misread. In one pass two of six independently claimed an SVG contained no ring (it did, as filled blobs) and
measured the ring's bounding box as the planet's, producing a confident "your radius is 1.82× wrong" that was itself
wrong. Verify every blocker against the tree or a fresh measurement before it becomes a work item.

Then publish a **"what the reviewers got wrong"** section with the evidence that refutes each claim. A wrong blocker
left standing gets re-raised by the next review; one silently dropped looks like it was never checked. Both cost the
same trust.

## Consolidation shape

1. Process record: reviewers, total findings, severity split.
2. Refutations, with evidence.
3. The findings that changed the plan — grouped by cause, each with the fix actually applied.
4. What survived — short; it is not a compliment, it is a list of things not to re-litigate.
5. Verdict per document: executable / executable after N fixes / not executable, and why.
6. Re-issue as a new revision. A "Revision 2 — binding amendments" block at the top of the spec, stating that it wins
   over the body, is cheaper and clearer than rewriting every paragraph — provided each amendment names what it
   replaces.
