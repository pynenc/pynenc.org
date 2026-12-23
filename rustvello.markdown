---
title: Using Rustvello
subtitle: Try it, see what it guarantees, and decide if it fits
description: "What Rustvello guarantees when a worker dies, how to try it in a minute, which database to choose, and when to use something else."
layout: page
permalink: /rustvello/
---

<div class="badges">
<a href="https://pypi.org/project/rustvello/"><img alt="PyPI version" src="https://img.shields.io/pypi/v/rustvello"></a>
<a href="https://crates.io/crates/rustvello"><img alt="crates.io version" src="https://img.shields.io/crates/v/rustvello"></a>
<a href="https://github.com/pynenc/rustvello"><img alt="license" src="https://img.shields.io/github/license/pynenc/rustvello"></a>
</div>

You call a function, a worker runs it, and a database remembers what happened. On SQLite and PostgreSQL, the queue, the state of every task and the results are in that one database, so they change together or not at all<img class="shroom-dot" src="/assets/img/shared/pynenc_logo.png" alt="">

## Start in Python

```bash
pip install rustvello
```

Save this as `shop.py` and run `python shop.py`:

```python
"""A first task with Rustvello."""

from rustvello import App

app = App(backend="sqlite", db_path="./tasks.db")


@app.task(max_retries=3)
def ship_order(order_id: str) -> str:
    """Run in a worker, up to four times if it fails."""
    return f"{order_id} shipped"


if __name__ == "__main__":
    app.run(block=False)  # a worker in this process, enough for a first try
    print(ship_order("order-1").result(timeout=30))
    app.stop()
```

In production the worker is its own process. Start as many as you need, and open the dashboard beside them:

```bash
python -m rustvello.worker shop:app
python -m rustvello.monitor shop:app --read-only
```

## Run the crash demo

```bash
curl -O https://pynenc.org/assets/examples/crash_demo.py
python crash_demo.py
```

<div class="pynmon-showcase" markdown="1">
<img src="/assets/img/rustvello/crash-demo.gif" width="960" height="560" alt="Terminal: worker-1 is killed with kill -9 while it runs order-3 and order-4. Worker-2 starts, runs both again, and all four results arrive" class="pynmon-screenshot lightbox-target">
</div>

The demo treats a worker as dead after 3 silent seconds, so you do not have to wait. The default is 5 minutes, and you can change it.

## What is guaranteed

| | SQLite, PostgreSQL | Redis, MongoDB, RabbitMQ |
|---|---|---|
| An accepted task is not lost when a process dies | Guaranteed | Best effort or not supported |
| A task has one final result | Guaranteed | Not tested with killed processes |
| A delayed retry survives a crash | Guaranteed | Best effort |

"Guaranteed" means that tests kill the process at each step, and a release does not ship unless they pass. The [guarantee matrix](https://rustvello.readthedocs.io/en/latest/guarantees.html) names the test behind each one.

<div class="disclaimer-box">
<strong>A task can run more than once.</strong> A worker may die after it charged a card and before it saved the result. The whole task then runs again, with the same invocation id, so you can use that id to avoid a second charge: <a href="https://rustvello.readthedocs.io/en/latest/idempotency.html">how to make side effects safe</a>.
</div>

## See what happened

<div class="pynmon-showcase" markdown="1">
<img src="/assets/img/rustvello/dashboard-timeline.png" width="1800" height="900" alt="Rustvello dashboard: a timeline with one lane per worker. Two striped bars mark the tasks that were running when a worker was killed; the other workers carry on" class="pynmon-screenshot lightbox-target">
</div>

The dashboard comes with the package. Here three workers share the orders of a shop. The two striped bars are the tasks that were running when the first worker was killed.

## What you get

<div class="feature-grid">
<div class="feature-card"><h4>Retries and timeouts</h4><p>Backoff with jitter, a deadline per attempt, and cancellation of queued or running tasks.</p></div>
<div class="feature-card"><h4>Schedules and triggers</h4><p>Start a task from cron, an event or another task's result. No separate scheduler process.</p></div>
<div class="feature-card"><h4>Concurrency limits</h4><p>One run at a time per task, per set of arguments, or per key such as a customer.</p></div>
<div class="feature-card"><h4>Queues and priorities</h4><p>Named queues, priorities, and one task for repeated submissions of the same key.</p></div>
<div class="feature-card"><h4>Workflows when you need them</h4><p>Groups, chains and chords that hold no worker while they wait. A retried workflow runs its body again from the start.</p></div>
<div class="feature-card"><h4>Python and Rust together</h4><p>Workers in both languages share one queue and call each other's tasks.</p></div>
</div>

## Start in Rust

Rustvello needs Rust 1.99 or later.

```bash
cargo add rustvello --features sqlite
cargo add tokio --features macros,rt-multi-thread
```

```rust
use rustvello::prelude::*;

#[rustvello::task]
fn add(x: i32, y: i32) -> i32 {
    x + y
}

#[tokio::main]
async fn main() -> RustvelloResult<()> {
    let app = Rustvello::builder()
        .app_id("my-app")
        .dev_mode(true) // run inline for a local try; drop it to use workers
        .auto_discover_tasks()
        .build().await?;

    let result = app.call(&AddTask::new(), AddParams { x: 1, y: 2 }).await?.result().await?;
    println!("{result}");  // 3
    Ok(())
}
```

## When to use something else

- **Workflows that sleep for days or wait for a person**: use Temporal or Restate. Rustvello does not have this today.
- **A large ecosystem with Django support**: use Celery. Rustvello is young (0.x), with no public record of large deployments.
- **Other languages than Python and Rust**: Temporal has SDKs for many.

The longer version is in [When to use Rustvello](https://rustvello.readthedocs.io/en/latest/when-to-use.html). Coming from Celery? [This page](https://rustvello.readthedocs.io/en/latest/migrating-from-celery.html) maps each feature.

## Links

[Documentation](https://rustvello.readthedocs.io) · [Source](https://github.com/pynenc/rustvello) · [Issues](https://github.com/pynenc/rustvello/issues) · [Changelog](https://rustvello.readthedocs.io/en/latest/changelog.html) · MIT License
