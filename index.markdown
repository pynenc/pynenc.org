---
title: Rustvello
subtitle: Background tasks for Python and Rust that survive a crash
description: "Rustvello runs background tasks for Python and Rust that survive a crash, and workflows when you need them. Start with one SQLite file, grow to PostgreSQL."
layout: page
permalink: /
---

Your worker dies in the middle of a job. With Rustvello the job is not lost: another worker notices and runs it again. Start with one SQLite file and no broker to install, and grow to PostgreSQL when you need more machines<img class="shroom-dot" src="/assets/img/shared/pynenc_logo.png" alt="">

```bash
pip install rustvello
```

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

<div class="cta-row">
<a class="cta cta-main" href="/rustvello/">More about Rustvello</a>
<a class="cta" href="https://rustvello.readthedocs.io">Documentation</a>
<a class="cta" href="https://github.com/pynenc/rustvello">GitHub</a>
</div>

## Kill a worker and see <img class="shroom-sm" src="/assets/img/shared/pynenc_logo.png" alt="">

<div class="pynmon-showcase" markdown="1">
<img src="/assets/img/rustvello/crash-demo.gif" width="960" height="560" alt="Terminal: worker-1 is killed with kill -9 while it runs order-3 and order-4. Worker-2 starts, runs both again, and all four results arrive" class="pynmon-screenshot lightbox-target">
</div>

`kill -9` stops the first worker in the middle of two orders. The second worker runs those two again, and all four results arrive. [Run it yourself](/rustvello/#run-the-crash-demo) with one file.

The tests do the same to every release: on SQLite and PostgreSQL they kill the process at each step of submitting, retrying and finishing a task. If an accepted task is lost, the release does not ship.

<div class="oss-callout">
<img class="shroom-float-right" src="/assets/img/shared/pynenc_logo.png" alt="">
<strong>100% open source. No strings attached.</strong><br>
No paid cloud edition, no premium tier, no enterprise upsell. Everything on this page is MIT-licensed.
</div>

## All the projects

<div class="feature-grid">
<a class="feature-card product-card" href="/rustvello/">
<h4>Rustvello</h4>
<p>Background tasks for Python and Rust that survive a crash, and workflows when you need them.</p>
</a>
<a class="feature-card product-card" href="/pynenc/">
<h4>Pynenc</h4>
<p>A Python framework for distributed tasks, with plugins for Redis, MongoDB and RabbitMQ.</p>
</a>
<a class="feature-card product-card" href="/piceli/">
<h4>Piceli</h4>
<p>Approve exactly what will change in your Kubernetes cluster, before it changes.</p>
</a>
<a class="feature-card product-card" href="https://github.com/pynenc/cistell">
<h4>Cistell</h4>
<p>Configuration for Python and Rust that tells you where each value came from.</p>
</a>
</div>

## From the blog

{% for post in site.posts limit:3 %}
- [{{ post.title }}]({{ post.url | relative_url }}), {{ post.date | date: site.date_format }}
{% endfor %}

[All posts](/blog/)
