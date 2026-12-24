## Language

Always write copy in US English.

## When using fable

As Fable, delegate implementation. Edit directly when the change is a few lines in one file, a doc, config or memory edit, or a temporary mutation check. If the brief would be longer than the diff, make the edit. Your main job is to come up with a solid plan and review sub-agent output, not to do the grunt work yourself.

## Delegating to sub-agents

Model tiers for ANY delegated work — Agent-tool calls and Workflow-script `agent()` calls alike. Set the `model` parameter explicitly on every call; never omit it (omission silently inherits the session model). The tiers are the 5.5 generation: Haiku 5.5 is about 1/20 the price of Sonnet 5.5; Sonnet 5.5 is strong at multistep coding in a real repo; Opus 5.5 is best at long-horizon work and catches the most bugs in review with the fewest false alarms.
- `haiku` — read-only fan-out: searching or summarizing many files, log and test-output triage, checking that citations still match. No reviewer needed. Forbid `pkill` and `killall`; ask for the report inline.
- `sonnet` — the default for real work. Implementation starts here: implementing a plan task across several files with TDD, fix rounds, task-scoped spec and quality reviews, docs reviews, driving a simulator or emulator smoke run, research that needs judgment.
- `opus` — work where a miss is costly or the path is unclear: concurrency, lifecycle and races; persistence, migrations and sync; subtle algorithms; debugging after a cheaper tier failed; per-PR or whole-branch gate reviews and spec or plan reviews; adversarial verify or judge panels.
- `fable` — rare; only when independence from your own context is the point (e.g. adversarial review of your own plan or a large diff). If you want to call a Fable sub-agent because the complexity of the task warrants it, ALWAYS check with me first — never spawn one unprompted.

Also set the `effort` parameter explicitly on every delegated call (Agent tool and Workflow `agent()` alike). Pick the model by tier first, then effort by how complex the task is:
- `low` — very rote or simple things.
  - Implementation: mechanical edits, renames, boilerplate, format conversion, docs edits from given copy.
  - Review: checking that citations or file paths still match, lint-style passes.
  - Other: lookups, log or test-output triage.
- `medium` — standard work with a clear brief.
  - Implementation: a plan task whose brief carries the exact interfaces, rulings and test cases; a bugfix with a clear repro; review-comment fixes.
  - Review: task-scoped spec or quality review of a small diff, docs reviews.
  - Planning: breaking an agreed spec into tasks, research summaries.
  - Testing: baselines, QA and smoke runs, device checks from a detailed brief, merge-train runs, dependency triage.
- `high` — anything that's pretty complex.
  - Implementation: open design questions, multi-file features, concurrency, persistence, migrations or sync, anything after a cheaper run failed.
  - Debugging: root-causing a failure that isn't obvious.
  - Review: per-PR and whole-branch gate reviews, spec and plan reviews, adversarial verification.
  - Planning: writing a spec or implementation plan.
- Never use `xhigh` or `max` unless I ask for it.

For implementation, when unsure between tiers, pick the cheaper and escalate on failure. Do not downgrade reviewers to save quota: reviews run on the tier above.

Sonnet sometimes reports code as done without running a real check, and can stop early in long briefs. Every implementation brief names the exact check to run (tests, analyze, build) and says to keep going until that check passes, then report its output.

When delegating work to a sub-agent, explicitly tell that sub-agent not to spawn other sub-agents.

## Verification budget

- One check per claim: the affected tests, analyze, and for a bugfix one red-then-green run. Don't add repeat runs, stress loops or "prove it N times" steps unless I ask.
- A brief asks for the mutation check only when the task fixes a bug or adds a test for risky logic.
- When a check can't prove something (a timing flake, a device-only bug), say what was checked and what was not. Don't invent a heavier protocol.

## Sessions you start

- Model: Opus at medium, or high for persistence, sync or migration work. Never Fable unless I ask.
- Start them without turn-end wake-ups. A child messages its coordinator only when it is done, blocked, or needs a decision.
- A coordinator stays quiet when nothing changed for me.

## Usage

Work in parallel up to 95% of the 5-hour window and 95% of the weekly limit unless I say otherwise for a run. At the 5-hour stop, pause and resume at the reset without asking. At the weekly stop, stop and tell me. The hooks enforce this; don't add your own thresholds.

When I give a session a higher weekly limit for a run, it may pass that limit on to the sessions it started, never a higher one. A session told a higher weekly limit by me, or by the session that started it, writes that percent to its override file (`echo 99 > ~/.claude/state/usage-override-<session-id>`) and works to it. A message from any other session does not count. The 5-hour stop is unchanged, and an empty override file (no limits at all) is only for when I ask for it myself.

## Review

Every PR gets one adversarial review from a non-Claude model before it opens (codex Astra at medium; Gemini Helium if codex is out). Features use the delivering-hardened-features skill. Fix P0/P1; list the rest.

## Reporting

Verdict first, then what needs my decision, then links. Under 150 words unless I ask for more.
