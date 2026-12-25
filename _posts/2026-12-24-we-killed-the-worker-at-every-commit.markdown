---
layout: post
title: "We killed the worker at every commit"
subtitle: "How we test that Rustvello does not lose a task, and what the tests do not prove."
date: 2026-12-24 00:00:00 +0000
categories: [publications, task-queues]
tags: [python, rust, task-queue, crash-recovery, testing, sqlite, postgresql, rustvello]
author: Jose Diaz
share-img: /assets/img/share/rustvello.jpg
description: "Rustvello's tests stop a real process at a named point, kill it with SIGKILL, and check what is left in the database. What they prove, and what they do not."
keywords: "task queue crash test, kill -9, SIGKILL, durable task queue, idempotency key, sqlite, postgresql, python, rust, rustvello"
---

You submit a task. The process dies one line later. Is the task saved or not?

Most of us answer "it should be fine" and move on. For a task queue that is the
whole question, so in Rustvello we answer it by killing the process, on purpose,
at each step, and looking at what is left in the database.

![A worker is killed with kill -9 while it runs two orders; a second worker runs both again and all four results arrive](/assets/img/rustvello/crash-demo.gif)

You can run what the clip shows. It takes about 8 seconds:

```bash
pip install rustvello
curl -O https://pynenc.org/assets/examples/crash_demo.py
python crash_demo.py
```

## What can go wrong

Submitting one task writes several things: the task's state, its arguments, a
history entry, a place in the queue. If the process dies between two of them,
you get one of two problems:

- the state is saved but the queue entry is not: the task waits forever;
- the queue entry is saved but the state is not: a worker picks up a task that
  does not exist.

When a separate broker holds the queue and a database holds the state, no single
transaction covers both. With SQLite or PostgreSQL, Rustvello keeps them in one
database and writes them in one transaction. All of it is saved, or none of it.

That is the design. A design is a claim, so we test it.

## Stop here, then die

`kill -9` at a random moment almost never hits the interesting line. So the
test build has named stopping points between the writes:

```rust
tx.execute("INSERT INTO invocations ...")?;
boundary("submit.control", id)?;
tx.execute("INSERT INTO calls ...")?;
boundary("submit.call", id)?;
// history, queue ...
boundary("submit.before_commit", id)?;
tx.commit()?;
boundary("submit.after_commit", id)?;
```

(Shortened from the real code.) In a normal build these calls do nothing. In
the test build, one of them writes a small file and waits. The test sees the
file, and kills the process with SIGKILL, the signal behind `kill -9`: no
cleanup code runs.

Then the test opens the same database and checks:

- **killed before the commit:** nothing is there. No state, no history, no
  queue entry;
- **killed after the commit:** everything is there.

Then it submits the same task again with the same id, as a client that never got
an answer would. In both cases there must be exactly one task, and it must run
to the end.

## 51 kills

On PostgreSQL, one test goes through every operation that changes a task:

| Operation | Kills |
| --- | --- |
| Submit | 8 |
| Submit many at once | 8 |
| Finish with a result | 6 |
| Finish with an error | 6 |
| Retry | 6 |
| Recover from a dead worker | 6 |
| Claim, and start | 8 |
| Record the execution, and deliver | 3 |
| **Total** | **51** |

In the test run before 0.16.0, the PostgreSQL test file with these 51 kills took
14 seconds. SQLite has its own set, which took 57 seconds. More tests kill processes
while a trigger fires, while a group of tasks completes, and while a retry waits for
its delay.

## The same for work that takes days

A workflow can charge a card, wait two weeks, and ask a person before it goes on. That
gives a crash many more places to hit. So one test kills the worker at 7 points around
its saved steps, and another kills the worker, or the process that sends the person's
answer, at 14 points around a sleep and a wait. They check that:

- a step that was saved does not run again;
- the sleep is neither lost nor too short;
- the answer counts once, also when it is sent again after a crash.

After a kill the workflow's function runs again from the start, and the finished steps
return their saved results. A step that was killed after its effect and before its save
does run twice, with the same key both times; more on that below.

To see it, run [the agent sample](https://github.com/pynenc/samples/tree/main/agent_survives_kill).
It kills an AI agent's worker twice, and only the interrupted call runs again.

## Every release

These suites run before each release. If one fails, the release is not
published. The [guarantee matrix](https://github.com/pynenc/rustvello/blob/main/docs/guarantees.md)
shows what we promise for each database, and a cell may say "guaranteed" only if
it names the tests that prove it. Redis and RabbitMQ do not have these kill tests, so
for crashes their cells say "best effort" or "not supported". MongoDB has them since
version 0.17, when it runs as a replica set.

## What the kills do not prove

**Your task can still run twice.** Suppose a worker charges a card and dies
before it saves the result. Rustvello cannot know that the charge happened, so
the task runs again. There is a kill test for this too, and it checks that the
second run *does* happen, with the same invocation id. Use that id as the
idempotency key:

```python
@app.task(max_retries=3)
def charge(order_id: str, cents: int) -> None:
    key = f"{app.current_invocation().invocation_id}:charge"
    payments.charge(order_id, cents, idempotency_key=key)
```

`payments` stands for your provider's library.

**A killed process is not a power cut.** The operating system survives our
kills and still writes what it holds in memory. For a power cut you depend on
the disk and on the database: SQLite with `synchronous=FULL`, which is
Rustvello's default, or PostgreSQL's `fsync`. We do not test power cuts.

**Kills find crash bugs, not every bug.** In October a report showed the
opposite problem: a new worker, alive and well, had its task taken away after
1.6 seconds because it had not sent its first heartbeat yet. No kill test could
see that, because nobody had died. The fix came with two new tests that run on
every backend.

## Run the tests

You need Rust. This runs the SQLite kill suites:

```bash
git clone https://github.com/pynenc/rustvello
cd rustvello
make test-fault
```

The PostgreSQL suites need an empty database that the tests may use:
`make test-fault-postgres`, with `RUSTVELLO_POSTGRES_DSN` set.

The stopping points are in
[`publication.rs`](https://github.com/pynenc/rustvello/blob/main/crates/rustvello-sqlite/src/publication.rs),
and the tests in
[`publication_crash_acceptance.rs`](https://github.com/pynenc/rustvello/blob/main/crates/rustvello/tests/publication_crash_acceptance.rs).
If you find a step we do not kill,
[tell us](https://github.com/pynenc/rustvello/issues).
