# Customer Service Triage Agent

A LangGraph multi-agent system that classifies customer inquiries, routes them
to specialist agents, recovers from failures and remembers customers.

## Setup (Windows + Git Bash)
- SWI-Prolog 9.3+ (tested with 10.1.19) and Python 3.14 (64-bit)
- `py -3.14 -m venv .venv` then `source .venv/Scripts/activate`
- `python -m pip install -r requirements.txt`
- Install PeTTa: clone https://github.com/trueagi-io/PeTTa, check out commit
  76ae601fadde375ee1198451c7502047e2634ef8, then `python -m pip install --only-binary=janus-swi <path>`

## Run
- `python main.py "I was charged twice" --thread demo1`
- Resume after a crash: `python main.py --thread demo1 --resume`
- Tests: `python -m pytest -q`
- Evaluation and comparison: `python -m eval.run_eval`

## Architecture

![Graph](docs/architecture.png)

Every inquiry enters through an `intake` node that cleans the message, then
the `triage` agent classifies it. It finds every category in the message
(billing, technical, shipping, general or complaint), the main one, and the
urgency. The `supervisor` turns those categories into an ordered plan, and
urgent inquiries get a complaint step first so a person sees them. It sends
the work to one specialist at a time, and each specialist reports back to the
supervisor, which checks the result. A successful step moves the plan on to
the next specialist.

Each specialist has a list of strategies, for example billing checks the
payment records first and falls back to the policy plus a manual check. When a
step fails, the `replan` node retries once if the tool errored, switches to
the next strategy, or escalates with a high-priority ticket, at most three
times per inquiry. When the plan is empty, `synthesize` combines the
successful results and chooses an action (`auto_reply`, `ask_clarification` or
`escalate_to_human`), and `save_memory` records the contact in the PeTTa
AtomSpace for next time.

Agents never call each other. They communicate only through the shared state
(`triage/state.py`): each node reads it and returns just the fields it
changed. LangGraph saves that state to SQLite after every node, so a crashed
run can resume from the last completed step.

| Part | Technology | Purpose |
|---|---|---|
| Orchestration | LangGraph | state, conditional routing, checkpoints |
| Long-term memory | PeTTa AtomSpace | policies, FAQs, customer history |
| Operational data | SQLite | payments, tickets |
| Checkpoints | SQLite (LangGraph) | crash recovery |

| Part | Technology | Purpose |
|---|---|---|
| Orchestration | LangGraph | state, conditional routing, checkpoints |
| Long-term memory | PeTTa AtomSpace | policies, FAQs, customer history |
| Operational data | SQLite | payments, tickets |
| Checkpoints | SQLite (LangGraph) | crash recovery |

## Bonus requirements
1. **AtomSpace memory:** `triage/memory.py`; facts survive restarts. Test: `tests/test_memory.py`
2. **Multi-agent:** Supervisor plus five specialists. Test: `tests/test_graph.py`
3. **Checkpoints:** `main.py`, test `tests/test_recovery.py`, evidence `docs/demo_output.txt`
4. **Replanning:** `triage/replanner.py` (retry, switch strategy, escalate; max 3)
5. **Automated evaluation:** `python -m eval.run_eval`, 14 deterministic cases
6. **Agent vs fixed workflow:** `triage/baseline.py`, results below

## Results
Run with `python -m eval.run_eval`: 14 deterministic cases (normal, ambiguous,
multi-intent, urgent, failed tool, replanning), the same classifier, agents
and data for both systems.

| metric | multi-agent | fixed workflow |
|---|---|---|
| primary category | 14/14 | 14/14 |
| all categories found | 14/14 | 14/14 |
| urgency | 14/14 | 14/14 |
| every intent handled | 14/14 | 8/14 |
| correct action | 14/14 | 11/14 |
| required reply text | 14/14 | 9/14 |
| all checks passed | 14/14 | 7/14 |
| recovery (failure cases) | 3/3 | 0/3 |
| mean nodes per inquiry | 9.1 | 5 |
| median time (ms) | 5.5 | 1.9 |

The fixed workflow failed cases M1, M2, U1, U2, F1, R1 and R2. Timing varies
by machine; every other number is identical on each run.

**Reading the results.** Routing accuracy is identical because both systems
use the same classifier, so the multi-agent design does not classify better.
Its advantage is in control flow. It handles messages with two problems (M1,
M2), escalates urgent inquiries (U1, U2) and recovers from failed tools by
retrying or switching strategy (F1, R1, R2). The fixed workflow can only run
one strategy once, so it fails all of these. The cost is about twice the
steps (9.1 against 5 nodes) and slightly more time. For simple single-problem
inquiries with working tools (N1 to N5, A1, A2) both systems give the same
result, so a fixed workflow would be enough if only those occurred. The cases
were written alongside the rules, so these results show that the two designs
behave differently, not how accurate either is on real customers.

## Design decisions
- **Rules instead of an LLM.** The assignment asks for rule-based
  classification and predefined replies, and it needs no paid API or GPU.
  Rules also make every run repeatable, so the evaluation can use exact
  expected results. The cost is brittleness with unseen phrasing (see
  limitations).
- **AtomSpace for knowledge, SQLite for transactions.** Policies, FAQs, known
  issues and customer history are facts that we look up by pattern, which suits
  the PeTTa AtomSpace. Payments and tickets are records that must be changed
  safely and not duplicated, which suits SQLite. A unique key on
  `(inquiry_id, reason)` means a repeated step cannot open a second ticket.
  At this small scale SQL alone could also have worked; the split keeps the
  two kinds of data separate.
- **Replanning is a graph node with a limit.** A failed step goes to a
  `replan` node, so retries, strategy switches and escalations show up in the
  node trace and can be tested. The node retries once, switches strategy, then
  escalates, with at most 3 replans per inquiry and a LangGraph recursion
  limit of 40, so a run always ends.
- **`durability="sync"` for checkpoints.** With LangGraph's default setting, my
  crash test restarted from the beginning. Writing each checkpoint before the
  next step starts makes the run resume exactly where it stopped. Nodes can
  still run again after a crash, so their side effects (tickets, memory
  writes) are made safe to repeat.
- **Customer text is always quoted as data.** Messages are stored in PeTTa
  with `json.dumps`, so a message containing MeTTa code is saved as text and
  never run. A test covers this.

## Known limitations
- Keyword rules miss unseen phrasing, sarcasm and most negations
- Replies are templates; no multi-turn conversation
- Specialists run one after another; the memory file is single-process
- Escalation only creates a ticket
- The 14 test cases were written alongside the rules, so results show the
  designs behave differently, not real-world accuracy