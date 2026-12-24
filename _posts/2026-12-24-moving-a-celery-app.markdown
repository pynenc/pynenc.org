---
layout: post
published: false
title: "Moving a Celery app"
subtitle: "One small shop, written with Celery and with Rustvello. Then we killed the workers of both in the middle of a payment."
date: 2026-12-24 12:00:00 +0000
categories: [publications, tasks]
tags: [python, celery, task-queue, migration, workflows, crash-recovery, rustvello]
author: Jose Diaz
share-img: /assets/img/share/rustvello.jpg
description: "What happens to a Celery task when its worker is killed, on RabbitMQ and on Redis, which two settings to check, and what the same app looks like with Rustvello."
keywords: "celery alternative, migrate from celery, celery task_acks_late, celery worker killed, celery visibility timeout, python task queue without broker, rustvello"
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

## Kill the Celery worker

The sample keeps Celery's queue in memory, so for this part we used real brokers. We sent
an order, and stopped the whole worker with `kill -9` while it charged the card. Then we
started a new worker:

| Broker | Settings | What happened to the order |
| --- | --- | --- |
| RabbitMQ or Redis | Celery's defaults | the payment is lost, and the order does not finish |
| RabbitMQ | `task_acks_late`, `task_reject_on_worker_lost` | it finishes a few seconds later |
| Redis | the same two | the payment waits for the visibility timeout, one hour by default |

This is not a bug in Celery. By default it tells the broker "done" before the task runs,
because a task that never runs twice is a fair choice too. If you want the other choice, it
takes two settings, and on Redis also a look at the
[visibility timeout](https://docs.celeryq.dev/en/stable/getting-started/backends-and-brokers/redis.html#visibility-timeout).

**If you stay with Celery, check those two settings today.** That is the most useful line
in this post.

## The same in Rustvello

In Rustvello the second choice is the default. The queue, the state and the results are in
one database, SQLite or PostgreSQL. A worker that dies stops sending its heartbeat, and
another one takes its tasks.

By default that takes about five minutes, so RabbitMQ with the two settings is quicker here.
You can make it shorter with `runner_dead_after_seconds`. The sample uses 3 seconds.

The interrupted payment runs again, so it can run twice. The step has a key that stays the
same, and your payment service uses it to take the money once.

## What changes in the code

The work itself did not change: `shop.py` is the same file for both. Around it:

| Celery | Rustvello |
| --- | --- |
| `fetch_price.delay("order-1", "kiwi").get()` | `fetch_price("order-1", "kiwi").result()` |
| `autoretry_for`, `retry_backoff=True` | `retry_for`, `retry_delay=1.0`, `retry_backoff=2.0` |
| `task_routes` in the settings | `queue="emails"` on the task |
| `beat_schedule` and a `beat` process | `app.trigger(nightly_report).on_cron("0 0 7 * * *").register()`, and no extra process |
| `chord` and `chain` | a function |

The last row is the big one. This canvas:

```python
def checkout(order: str, skus: list[str]):
    prices = group(fetch_price.s(order, sku) for sku in skus)
    paid = chord(prices, charge.s(order))
    return chain(paid, send_receipt.s(order)).apply_async()
```

becomes this:

```python
@app.workflow
def checkout(order: str, skus: list[str]) -> str:
    root = workflow_root()
    prices = [
        root.submit_step(f"price of {sku}", fetch_price, order, sku)
        for sku in skus
    ]
    total = sum(app.wait_results(prices, timeout=60))
    amount = root.step("charge", charge, order, total)
    receipt = root.submit_step("receipt", send_receipt, amount, order)
    return app.wait_results([receipt], timeout=60)[0]
```

After a crash the function runs again from the start, and its finished steps return their
saved results. It holds one place in a worker while it waits. If you want to keep the shape
of your canvas, there are `app.group`, `app.chord` and `app.chain`.

## What you lose

- `eta` and `countdown`
- `rate_limit`
- signals such as `task_failure`
- Django support
- brokers: the full promises hold on SQLite and PostgreSQL only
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
