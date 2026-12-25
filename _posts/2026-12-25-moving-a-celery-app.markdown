---
layout: post
title: "Moving a Celery app"
subtitle: "One small shop, written with Celery and with Rustvello. Then we killed the workers of both in the middle of a payment."
date: 2026-12-25 09:00:00 +0000
categories: [publications, tasks]
tags: [python, celery, task-queue, migration, rate-limit, crash-recovery, rustvello]
author: Jose Diaz
share-img: /assets/img/share/rustvello.jpg
description: "One checkout written with Celery and as plain Python with Rustvello, what happens to a payment when its worker is killed, which two Celery settings to check, and what you gain and lose by moving."
keywords: "celery alternative, migrate from celery, celery chord alternative, celery task_acks_late, celery worker killed, celery visibility timeout, celery rate limit all workers, python task queue without broker, rustvello"
---

We took one small shop and wrote it twice, with Celery and with Rustvello. An order asks a
supplier for prices, charges a card and mails a receipt. Then we killed workers in the
middle of the payment, in both.

![The same order goes through both shops, then the Rustvello worker is killed in a payment](/assets/img/rustvello/celery-before-after.gif)

You can run it. It takes about 15 seconds and needs no server:

```bash
git clone https://github.com/pynenc/samples
cd samples/celery_before_after
uv sync
uv run python sample.py
```

## The checkout is plain Python

The shop asks for all prices at the same time. When it has them, it charges the card, and
then it sends the receipt. In Celery you describe that order of work, and Celery runs it:

```python
def checkout(order: str, skus: list[str]):
    prices = group(fetch_price.s(order, sku) for sku in skus)
    paid = chord(prices, charge.s(order))
    return chain(paid, send_receipt.s(order)).apply_async()
```

In Rustvello you write it down as it happens:

```python
@app.task
def checkout(order: str, skus: list[str]) -> str:
    prices = [fetch_price(order, sku) for sku in skus]
    amount = sum(app.wait_results(prices, timeout=60))
    charge(order, amount).result(timeout=60)
    return send_receipt(order, amount).result(timeout=60)
```

A call submits a task, so all prices are asked at once. The next line waits for them. If a
large order needs one more check, that is an `if`.

Celery's documentation [advises against waiting inside a
task](https://docs.celeryq.dev/en/stable/userguide/tasks.html#avoid-launching-synchronous-subtasks),
and for a good reason: the waiting tasks can take every place in the worker, and then nobody
is left to do the work they wait for. In Rustvello, since version 0.17, waiting tasks no
longer block a worker. It lends each of them one extra place, only for work that somebody
waits for. We sent 16 orders at once to a worker with 4 places, and all of them finished.

The work itself did not change: `shop.py` is the same file for both. The rest is mostly new
names:

| Celery | Rustvello |
| --- | --- |
| `fetch_price.delay("order-1", "kiwi").get()` | `fetch_price("order-1", "kiwi").result()` |
| `autoretry_for`, `retry_backoff=True` | `retry_for`, `retry_delay=1.0`, `retry_backoff=2.0` |
| `task_routes` in the settings | `queue="emails"` on the task |
| `beat_schedule` and a `beat` process | `app.trigger(nightly_report).on_cron("0 0 7 * * *").register()`, and no extra process |
| a broker and a result backend | one database |

## Kill the worker in a payment

The sample keeps Celery's queue in memory, so for this part we used real brokers. We sent
an order, and stopped the whole worker with `kill -9` while it charged the card. Then we
started a new worker:

| Celery on | Settings | What happened to the order |
| --- | --- | --- |
| RabbitMQ or Redis | Celery's defaults | the payment is lost, and the order does not finish |
| RabbitMQ | `task_acks_late`, `task_reject_on_worker_lost` | it finishes a few seconds later |
| Redis | the same two | the payment waits for the visibility timeout, one hour by default |

This is not a bug in Celery. By default it tells the broker "done" before the task runs,
because a task that never runs twice is a fair choice too. If you want the other choice, it
takes two settings, and on Redis also a look at the
[visibility timeout](https://docs.celeryq.dev/en/stable/getting-started/backends-and-brokers/redis.html#visibility-timeout).
**If you stay with Celery, check those two settings today.**

In Rustvello the second choice is the default. A worker that dies stops sending its
heartbeat, and another one takes its tasks. By default that takes about five minutes, so
RabbitMQ with the two settings is quicker here. You can make it shorter with
`runner_dead_after_seconds`. The sample uses 3 seconds.

The interrupted payment runs again, and so does the `checkout` that waited for it. It starts
from the top: it asks for the prices again and sends the payment again. So give your payment
service the order number as the key. The key is the same every time, and the service takes the
money once. With Celery you need that key too, because there the payment can also run twice.

If finished work must not run again, turn `checkout` into a workflow. More about that below.

## What you gain

### A rate limit for all workers together

The supplier allows 60 questions a minute:

```python
@app.task(rate_limit="60/m")
def fetch_price(order: str, sku: str) -> int: ...
```

Celery has the same option, but it counts for each worker: with five workers, `60/m` means
300. Rustvello counts all workers together. A question over the limit waits in the database
and holds no worker. With `rate_limit_by="keys"` and `key_arguments=["customer"]`, each
customer has a limit of their own.

### A limit on parallel runs

The supplier answers three questions at the same time, and not more:

```python
@app.task(concurrency="task", running_concurrency=3, on_concurrency_limit="wait")
def fetch_price(order: str, sku: str) -> int: ...
```

This one also counts over all your workers, and it can count per customer too. Celery has no
such limit on a task. The usual ways are a queue of its own with a small worker, or a lock
that you write.

### Workflows

A large order needs a manager, who answers on Monday. Until then no worker should wait, and
after a crash nobody should be asked twice. In Rustvello this is a function too:

```python
@app.workflow
def large_order(order: str, amount: int) -> str:
    root = workflow_root()
    root.step("ask", ask_manager, order)
    answer = root.wait_signal("approval", timeout=timedelta(days=7))
    if not answer["ok"]:
        return f"{order}: refused"
    root.step("charge", charge_card, order, amount)
    return f"{order}: paid"
```

While it waits for the answer it holds no worker. After a crash it runs again from the start,
and its finished steps return their saved results. A step that was cut off in the middle runs
again, so the payment still needs its key.

You do not need this to move. Start with plain tasks.

## What you lose

- `eta` and `countdown`
- signals such as `task_failure`
- Django support
- your broker, if you want the full promises: they hold on SQLite, PostgreSQL and a MongoDB
  replica set. Redis and a single MongoDB server work too, with weaker ones
- years of other people's experience. Celery has them, and Rustvello is young

If one of these matters to you, stay with Celery.

## Moving step by step

1. Move the work into functions that know neither system.
2. Write the new app beside the old one. Both can live in one project.
3. Send new work to the new app, and let the Celery workers finish their queue.
4. Stop the Celery workers, `beat` and the broker.

The [migration guide](https://github.com/pynenc/rustvello/blob/main/docs/migrating-from-celery.md)
goes through Celery feature by feature. If something you use is missing there,
[tell us](https://github.com/pynenc/rustvello/issues).
