"""
Seed script for loglies — generates realistic test data covering every scenario:
- Task completed on time
- Task overrun
- Task underrun
- Task still open (no end)
- Task with interruptions
- Task with reflections
- Task with context switches
- Task with no interruptions/reflections
- Short tasks, long tasks
"""
import sqlite3
import uuid
from datetime import datetime, timezone, timedelta

DB_PATH = "data.db"


def utc(dt: datetime) -> str:
    return dt.isoformat()


def uid() -> str:
    return str(uuid.uuid4())


now = datetime.now(timezone.utc)


def mins(n: int) -> timedelta:
    return timedelta(minutes=n)


# ── Tasks ────────────────────────────────────────────────────────────────────
# (id, title, est_duration, confidence, focus, complexity, start, end)
tasks = [
    # 1. Completed on time
    (uid(), "Write unit tests", 30, 8, 7, "Normal", now - mins(200), now - mins(170)),
    # 2. Overrun — took 2x
    (uid(), "Fix auth bug", 30, 6, 6, "Normal", now - mins(160), now - mins(100)),
    # 3. Underrun — finished early
    (uid(), "Update README", 60, 9, 8, "Easy", now - mins(95), now - mins(75)),
    # 4. Hard task, overrun badly
    (uid(), "Refactor DB layer", 60, 4, 5, "Hard", now - mins(70), now - mins(10)),
    # 5. Still open — no end
    (uid(), "Design new CLI commands", 45, 7, 6, "Normal", now - mins(20), None),
    # 6. Very short task, completed
    (uid(), "Reply to email", 10, 9, 9, "Easy", now - mins(500), now - mins(492)),
    # 7. Long task, completed on time
    (
        uid(),
        "Implement inferencer",
        120,
        5,
        7,
        "Hard",
        now - mins(800),
        now - mins(670),
    ),
    # 8. Completed with low confidence
    (uid(), "Migrate old schema", 90, 3, 4, "Hard", now - mins(650), now - mins(530)),
]

task_ids = [t[0] for t in tasks]

# ── Interruptions ────────────────────────────────────────────────────────────
# (id, task_id, title, start, end)
interruptions = [
    # task 2 (Fix auth bug) — 2 interruptions
    (uid(), task_ids[1], "Slack message", now - mins(155), now - mins(150)),
    (uid(), task_ids[1], "Coffee break", now - mins(140), now - mins(130)),
    # task 4 (Refactor DB layer) — 1 long interruption
    (uid(), task_ids[3], "Team standup", now - mins(65), now - mins(45)),
    # task 7 (Implement inferencer) — 3 interruptions
    (uid(), task_ids[6], "Phone call", now - mins(790), now - mins(785)),
    (uid(), task_ids[6], "Bathroom break", now - mins(760), now - mins(755)),
    (uid(), task_ids[6], "Colleague question", now - mins(730), now - mins(720)),
    # task 8 (Migrate old schema) — 1 open interruption (never stopped)
    (uid(), task_ids[7], "Got distracted", now - mins(600), now - mins(590)),
    # task 5 (still open) — 1 open interruption
    (uid(), task_ids[4], "Quick chat", now - mins(15), None),
]

# ── Reflections ──────────────────────────────────────────────────────────────
# (id, task_id, focus, complexity, created_at)
reflections = [
    # task 1 — matched estimation
    (uid(), task_ids[0], 8, "Normal", now - mins(169)),
    # task 2 — harder than expected
    (uid(), task_ids[1], 5, "Hard", now - mins(99)),
    # task 3 — easier than expected
    (uid(), task_ids[2], 9, "Easy", now - mins(74)),
    # task 4 — much harder
    (uid(), task_ids[3], 3, "Hard", now - mins(9)),
    # task 6 — easy as expected
    (uid(), task_ids[5], 9, "Easy", now - mins(491)),
    # task 7 — two reflections (mid + end)
    (uid(), task_ids[6], 6, "Hard", now - mins(740)),
    (uid(), task_ids[6], 7, "Hard", now - mins(669)),
    # task 8 — no reflection (scenario: forgot to reflect)
]

# ── Context Switches ─────────────────────────────────────────────────────────
# (id, from_task_id, to_task_id, start, end)
# task 5 (design CLI) was started on top of task 4 (refactor DB)
context_switches = [
    # bootstrap — first task ever started from nothing
    (uid(), None, task_ids[0], now - mins(200), now - mins(170)),
    (uid(), task_ids[0], task_ids[1], now - mins(160), now - mins(100)),
    (uid(), task_ids[1], task_ids[2], now - mins(95), now - mins(75)),
    (uid(), task_ids[2], task_ids[3], now - mins(70), now - mins(10)),
    # task 5 interrupted task 4 midway (context switch out before task 4 ended)
    (uid(), task_ids[3], task_ids[4], now - mins(20), None),
    # older standalone tasks with their own contexts
    (uid(), None, task_ids[5], now - mins(500), now - mins(492)),
    (uid(), None, task_ids[6], now - mins(800), now - mins(670)),
    (uid(), task_ids[6], task_ids[7], now - mins(650), now - mins(530)),
]

# ── Insert ───────────────────────────────────────────────────────────────────
conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")
cur = conn.cursor()

print("Seeding tasks...")
for t in tasks:
    cur.execute(
        "INSERT INTO tasks VALUES (?,?,?,?,?,?,?,?)",
        (t[0], t[1], t[2], t[3], t[4], t[5], utc(t[6]), utc(t[7]) if t[7] else None),
    )

print("Seeding interruptions...")
for i in interruptions:
    cur.execute(
        "INSERT INTO interruptions VALUES (?,?,?,?,?)",
        (i[0], i[1], i[2], utc(i[3]), utc(i[4]) if i[4] else None),
    )

print("Seeding reflections...")
for r in reflections:
    cur.execute(
        "INSERT INTO reflections VALUES (?,?,?,?,?)",
        (r[0], r[1], r[2], r[3], utc(r[4])),
    )

print("Seeding context switches...")
for cs in context_switches:
    cur.execute(
        "INSERT INTO context_switches VALUES (?,?,?,?,?)",
        (cs[0], cs[1], cs[2], utc(cs[3]), utc(cs[4]) if cs[4] else None),
    )

conn.commit()
conn.close()

print("\nDone. Scenarios covered:")
print("  ✓ completed on time        → Write unit tests")
print("  ✓ overrun 2x               → Fix auth bug")
print("  ✓ underrun                 → Update README")
print("  ✓ hard task overrun        → Refactor DB layer")
print("  ✓ still open               → Design new CLI commands")
print("  ✓ very short task          → Reply to email")
print("  ✓ long task with 3 intrs   → Implement inferencer")
print("  ✓ no reflection            → Migrate old schema")
print("  ✓ open interruption        → Quick chat (task 5)")
print("  ✓ bootstrap context (None) → first task from nothing")
print("\nRun: loglies task list")
