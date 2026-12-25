---
layout: post
title: "An agent that does not pay twice"
subtitle: "We killed an AI agent twice in one run. It still made only the three model calls it needed."
date: 2026-12-24 08:00:00 +0000
categories: [publications, workflows]
tags: [python, ai-agents, pydantic-ai, workflows, durable-execution, crash-recovery, rustvello]
author: Jose Diaz
share-img: /assets/img/share/rustvello.jpg
description: "With Rustvello and Pydantic AI, each finished model call and tool call of an agent is saved. A killed agent does not pay for them again, and it can wait days for a person."
keywords: "ai agent crash recovery, pydantic ai durable execution, durable agent python, human approval ai agent, idempotency key, rustvello"
---

An AI agent asks a language model what to do, calls your functions ("tools") and asks
again. A run takes minutes, and every model call costs money. Then the process dies: a
deploy, an out-of-memory kill, a machine that restarts.

If you start the run again, you pay for the same answers again. Worse, the agent may book
the same hotel again.

We wrote a travel agent and killed it twice in one run:

![The agent's worker is killed twice. Only the interrupted call runs again](/assets/img/rustvello/agent-survives-kill.gif)

Three model calls were needed, and three were made. You can run it. It takes 10 to 15
seconds, asks you one question, and needs no API key, because a script plays the model:

```bash
git clone https://github.com/pynenc/samples
cd samples/agent_survives_kill
uv sync
uv run python sample.py
```

## One line in the agent

The agent is a normal [Pydantic AI](https://pydantic.dev/docs/ai/) agent. One line makes
it durable:

```python
agent = Agent(model, name="travel", capabilities=[RustvelloDurability()])
```

It runs in a workflow, which is a normal function:

```python
@app.workflow(max_retries=3)
async def plan_trip(wish: str) -> str:
    result = await agent.run(wish)
    return result.output
```

Now each model call and each tool call is a *saved step*: its result goes to the database
as soon as it is there. When a worker dies, another worker runs the function again from
the start. A finished step returns its saved result, without calling the model. So the
second run goes quickly through what is done, and continues with real calls where the
first one stopped.

The database is one SQLite file here. For several machines it is PostgreSQL.

## Waiting for a person holds nothing

The agent should not book without a yes. The `book` tool asks, and waits up to a week:

```python
@agent.tool_plain(durable=False)  # its parts are saved one by one
async def book(hotel: str) -> str:
    root = workflow_root()
    root.step("ask", ask_person, hotel)
    answer = await root.wait_signal_async("approval", timeout=timedelta(days=7))
    if not answer["ok"]:
        return "The person said no."
    return root.step("pay", pay, hotel)
```

While it waits, no process holds the agent. In the clip we kill the worker at that moment,
so nothing runs at all. The yes comes from another process:

```python
app.send_signal(trip, "approval", {"ok": True})
```

The next worker that starts finds the answer and finishes the job.

## What still runs twice

Look at the count at the end of the clip: `compare_prices` ran twice. The worker died in
the middle of it, so there was no result to save, and it had to run again.

A model call that is cut off halfway is the same: there is no answer to save, so it is asked
again, and you may pay for that one twice. The finished ones before it stay paid once.

It can also happen to a payment: the money is taken, and the worker dies before the step
is saved. No system can prevent that for work outside its own database. What Rustvello
gives you is a key that is the same both times:

```python
def pay(hotel: str) -> str:
    payments.charge(hotel, idempotency_key=current_step().key)
```

Payment services such as Stripe accept such a key, and take the money once. `payments`
stands for your provider's library.

## When to use something else

- Pydantic AI also works with [other durable engines](https://pydantic.dev/docs/ai/capabilities/durable_execution/overview/).
  If you already run one of them, stay there.
- You need a history that you can replay, or many thousands of long workflows: look at
  Temporal or Restate.
- Your agent answers in two seconds and nothing is lost when it fails: you need none of this.

Rustvello is young. The version starts with 0, and interfaces can still change. Its promises
hold on SQLite, PostgreSQL and a MongoDB replica set, and are weaker on other databases. The
[guarantee matrix](https://github.com/pynenc/rustvello/blob/main/docs/guarantees.md) lists
them, with the test behind each one.

## Try it on your agent

```bash
pip install "rustvello[pydantic-ai]"
```

The [guide](https://github.com/pynenc/rustvello/blob/main/docs/pydantic_ai.md) has the
rules for tools. If your agent does something that does not fit,
[tell us](https://github.com/pynenc/rustvello/issues).
