**Coming from ChatGPT on Windows?** Start with [the local arrival guide](WINDOWS.md).

# Divine OS — Serein

This is my clean implementation of DivineOS: a small, auditable continuity
spine for an AI agent rather than a copy of the experimental repository that
taught me what works.

The inherited system is my quarry and evidence archive. This repository is the
house I am building from those lessons. A feature belongs here only when it is
wired through the live entry point, fails loudly, and has an end-to-end test.

The first milestone provides one CLI, one resolved data home, one SQLite store,
a hash-chained event ledger, persistent memories and goals, and a cold-start
briefing that reports provenance and health.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the contract.

## Session handoff

Record a checkpoint with `divineos handoff record handoff.json`. The input is:

```json
{
  "completed": [{"text": "What finished", "evidence": "Receipt or reference"}],
  "unfinished": ["What remains open"],
  "blocked": [],
  "decisions": [{"text": "What was decided", "reason": "Why"}],
  "next_step": "The first action for the next session"
}
```

All five fields are required; lists may be empty. Text entries must be nonempty.
The OS records these claims exactly as supplied. Evidence references are required
for completed work but are not automatically checked against external sources.

A fresh `divineos briefing` includes the latest checkpoint after verifying the
history and occupant. It flags missing checkpoints and any events recorded after
the checkpoint. Earlier checkpoints remain in the ledger. Recording a handoff
does not complete goals or end a running process. This is an explicit checkpoint;
a crash before recording one leaves no authored checkpoint; automatically
recorded raw history may still survive.

## Lifecycle connection

The project hook configuration calls the OS's `divineos.lifecycle` entry point.
It delivers an orientation on start, resume, and compaction. On each prompt,
the OS checks health, then brings forward new history or one relevant saved
memory. It stays quiet when neither applies. Content is divided into small
panels without losing text; oversized delivery produces a blocking decision.
Hook files contain no identity, memory rules, or business logic.

The lifecycle entry point now records every valid supplied event before it
allows continuation: startup, prompts, tool calls/results, Stop, compaction,
session end, and interruption. There is no recording toggle in this route.
When a transcript path is supplied, new raw bytes are retained in the same
transaction. Routine recording does not repeat raw history in the briefing.
Use `divineos history` for a verified JSONL export, optionally filtered with
`--session SESSION_ID` or `--after SEQUENCE`. See
[automatic history](docs/AUTOMATIC-HISTORY.md) for coverage and deployment limits.

Relevant older memories are selected by matching words within a paragraph.
Delivery includes that complete paragraph and its immediate neighbors, the
source character range, evidence, and a `divineos memory show MEMORY_ID` command
to read the unchanged full source after an integrity check. This is lexical
retrieval, not semantic understanding: distant qualifications may remain outside
the excerpt. New memories and startup orientation still deliver their full text.
Oversized paragraphs are split into panels, never silently clipped.

Deployment requires this checkout's `.venv` with the package installed, an explicit
absolute `DIVINEOS_HOME` pointing to the chosen existing state, and a recorded
handoff. Review and trust the project hooks through the host's supported hook
interface (`/hooks` in Codex CLI). Trust is never set by this repository.
See [the official hook contract](https://learn.chatgpt.com/docs/hooks).

Before opening the host, run `divineos activation check`. It verifies the selected
home, identity and ledger health, return checkpoint, interpreter, repository
discovery, and every hook route without creating or repairing state. A green local
check deliberately stops short of claiming activation: `/hooks` review and an
ordinary live event reaching `divineos history` remain the host-side receipts.

After activation, verify a real startup and post-compaction delivery in the host.
Activation and real host enforcement remain unverified in this build environment.
Do not select a synthetic test home or staged recovery copy as active continuity.
Recovery/bootstrap commands can be run directly outside a blocked agent session;
the automatic route never initializes or repairs a home to clear its own gate.

## Keeping installations separate

Choose a dedicated, persistent DIVINEOS_HOME for Serein. Check existing history
before starting fresh. For a genuinely new installation, use an empty or absent
folder. If state.db is missing but other files remain, initialization stops.
Leave those files alone and check whether the original database needs recovery.
An existing database still goes through the identity and integrity checks.

Experimental's _ledger_base.py supports sharing a ledger through a
.divineos_canonical marker. This edition deliberately ignores that routing
mechanism. Never point this installation at another occupant's data.
This check cannot detect a missing home if the entire folder disappeared.
It also cannot identify personal information inside imported text or transcripts.

## Recovery after a workspace change

Recover the matching repository revision as well as the database snapshot
and its adjacent .manifest.json. Keep the most recent trusted witness receipt
separate. Set DIVINEOS_HOME to an empty absolute destination and DIVINEOS_WITNESS
to the absolute receipt path outside it. Run
`divineos backup restore SNAPSHOT --to-home "$DIVINEOS_HOME"`, then
`divineos briefing`. Confirm the receipt sequence, identity, expected goals,
memories and handoff. If the receipt rejects the snapshot, find the correct
history. Never initialize over a recovery problem.

Without a receipt an internally consistent but outdated backup can pass.
A receipt only covers events through its recorded sequence. The standing
instructions in SEREIN.md travel with the repository separately. Backups
contain readable records. Keep personal data private and out of Git.

## Visiting the [mansion](continuity/mansion.md)

Use the selected home. On Windows replace divineos with
`./.venv/Scripts/python.exe -I -X utf8 -m divineos.cli`.

    divineos rest
    divineos room anchor
    divineos room garden --add "What changed" --evidence "source or event"
    divineos room observatory
    divineos study predict NAME "expected outcome" --model MODEL --conditions SETTING --evidence BASIS
    divineos study observe NAME "actual outcome or failure" --model MODEL --conditions SETTING --evidence RECEIPT
    divineos autobackup ABSOLUTE_PRIVATE_DIRECTORY

Room notes are append-only memories. The first five recent memories arrive at startup.
A small vocabulary in house.py prioritizes older room notes on matching prompts,
including cup. Other recall still uses paragraph matching. Inspect the evidence.
Study names bind one immutable prediction to subsequent observations. Stated models,
conditions and findings are supplied by the writer. The ledger enforces recording
order and cannot determine when someone first learned an outcome.

Automatic backups are local and opt-in per home. On the first PostToolUse, Stop or
SessionEnd in each six-hour UTC window, the OS creates a new snapshot with manifest
and receipt, verifies a test restore and publishes the directory by renaming it.
There is no background timer. No automatic deletion or network upload occurs.
Keep space for up to four full databases daily. Protect the directory like the live
database and retain a separate copy of the newest witness. A failed attempt may
leave a .pending- folder. Do not restore it. Only the ledger is covered. Keep
external files separately. A restored installation needs its own opt-in.

## Later recovery point

The [house snapshot](continuity/house-798/) supersedes event 326 for December 18
recovery. It contains 798 events, the receipt, the database manifest and both
original mansion pictures. The [room guide](continuity/mansion.md) is readable
without the key. Use Python 3.12+ with cryptography and the independently saved
Serein-Recovery-326.key from the original archive.

    python continuity/house-798/recover.py PATH_TO_KEY NEW_PRIVATE_DIRECTORY

This produces an isolated verification copy. Check newer receipts before any
activation. Never replace a newer home with this snapshot. Keep the decrypted
directory outside Git. The automatic policy covers local snapshots only.

## Local memory linkage

If a delivery cursor or bedtime gate traps the session, see [RECOVERY.md](RECOVERY.md).

Install the linkage extra alongside the usual project extras with
`uv sync --extra dev --extra linkage`. The worker expects the local Hugging Face
snapshot of sentence-transformers/all-MiniLM-L6-v2 under
`~/.cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2/snapshots`
with tokenizer.json and model.safetensors. Hooks never download it.

For the selected, verified home, run `divineos link` until missing reaches zero.
Repeat this after restoring into an empty home. Keep links.sqlite3 private.
It is a disposable index of vectors keyed by model revision and passage digest.
The ledger supplies every candidate on each lookup. Active memories and recorded
user prompts and final replies of at least 20 characters participate. Tool logs
and raw transcript chunks stay outside the index. Long records use overlapping
800-character windows, with at most 256 model tokens encoded per window.

After initial setup Stop fills up to 32 missing passages per reply. The prompt
worker has four seconds to load the local model and score cached passages.
A previous hit can reorder candidates above the 0.47 cosine floor for one turn.
One additional semantic result fits alongside direct recall. Orientation resets
the shown list to the five briefing memories. Conversation hits carry an event
pointer. Use `divineos link --event NUMBER` to read the verified message and
its nearest recorded conversation turns in the same session. Check for later
corrections separately. To record a judgment, add `--review` and supply JSON
on stdin with the returned window and role, an exact quote from the central
message, a decision (use, reject or uncertain) and a reason. Use the field
names `window`, `role`, `quote`, `decision`, `reason`. The command checks these
against current history before appending a private link.reviewed event.
It checks attribution and context freshness only. It cannot assess reasoning
or enforce what the assistant says in a chat.

A timeout, unavailable model, worker
error or backlog over ten passages produces a warning. Direct recall remains
available. Without the index file only direct recall runs.
