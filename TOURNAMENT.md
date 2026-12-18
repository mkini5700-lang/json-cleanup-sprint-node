# Tournament — JSON cleanup program drafts

Judged in the brief's order: correctness on every case, then efficiency,
then clarity, then output discipline. Brevity for its own sake does not
count, and a clever trick that hides the algorithm counts for less.

## Draft A — golfed one-liner (Object + reduce)

```js
const a=JSON.parse(require('fs').readFileSync(0,'utf8'));
console.log(JSON.stringify(Object.values(
  a.reduce((m,r)=>(m[r.id]??=r,m),{})).sort((x,y)=>x.id-y.id)));
```

Mostly correct (`??=` keeps the first record), but ids are coerced to
object string keys, integer-like keys get special iteration order, the
algorithm is hidden inside a comma expression, and empty stdin crashes
`JSON.parse`. Loses on clarity and edge-case confidence.

## Draft B — async stream accumulation

Read stdin chunk by chunk with `process.stdin.on("data", ...)`, join,
parse on `"end"`, then the same Map dedupe and sort. Correct and
streaming-friendly, but the input must be parsed as one JSON array
anyway, so the async machinery is needless extra work and more surface
for a maintainer (or judge) to distrust. Loses on efficiency of
expression and clarity.

## Draft C — Set of seen ids + survivors array + subtraction sort

```js
const seen = new Set();
const survivors = [];
for (const record of records) {
  if (!seen.has(record.id)) { seen.add(record.id); survivors.push(record); }
}
survivors.sort((a, b) => a.id - b.id);
```

Correct, one pass, readable — a strong runner-up. Two small deficits
against the brief: it tracks seen ids beside the records rather than
indexing records by id in one structure, and `a.id - b.id` asks the
reader to trust subtraction at the extremes of the safe-integer range
(the sign is in fact always right, but it is not obviously right).

## Draft D — winner: Map index + explicit numeric comparator

One pass indexes the first record per id in a `Map` (later duplicates,
whatever data they carry, are simply never set), then
`[...firstById.values()]` is sorted with
`(a, b) => (a.id > b.id) - (a.id < b.id)` — plainly numeric, never
string order, and exact even for the largest safe-integer ids and
negatives. Synchronous `fs.readFileSync(0, "utf8")` is the simplest
correct stdin read for a whole-array JSON input; trimming first also
absorbs surrounding whitespace (and a BOM), and empty input yields
`[]` instead of a parse crash. Output is exactly
`JSON.stringify(cleaned)` plus the newline from `console.log` — no
logging, standard library only. Readable names (`firstById`,
`cleaned`), comments only where they explain a choice.

## Verdict

D beats C on brief-fit (index by id, obviously-exact comparator) at
equal correctness and efficiency; both beat B (needless async) and A
(hidden algorithm, string-key coercion). D is the submitted program,
well under the 1000-character cap without golfing.
