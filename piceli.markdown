---
title: Piceli
subtitle: Approve exactly what will change in your Kubernetes cluster
description: "Piceli shows what a deploy would change in your Kubernetes cluster and applies only the plan you approved. Apps are written in typed Python."
layout: page
permalink: /piceli/
---

<div class="badges">
<a href="https://pypi.org/project/piceli/"><img alt="PyPI version" src="https://img.shields.io/pypi/v/piceli"></a>
<a href="https://github.com/pynenc/piceli"><img alt="license" src="https://img.shields.io/github/license/pynenc/piceli"></a>
</div>

Piceli compares your app with the live cluster and shows you every change. You approve that plan by its hash. If the cluster or the plan changed since, nothing runs<img class="shroom-dot" src="/assets/img/shared/pynenc_logo.png" alt="">

<div class="pynmon-showcase" markdown="1">
<img src="/assets/img/piceli/deploy-flow.gif" alt="Terminal: piceli deploy shows a plan, the plan hash is approved, and each stage runs until the app is ready" class="pynmon-screenshot lightbox-target">
</div>

<div class="disclaimer-box">
<strong>Pre-alpha.</strong> Commands and APIs change between releases, always with a changelog entry.
</div>

## Try it without a cluster

```bash
pip install piceli
```

Save this as `app.py`:

```python
from piceli import App, Checks, Pipeline, Target

target = Target.kubeconfig(
    "hello.kubeconfig",  # an explicit file; never ~/.kube/config
    context="kind-hello",  # an explicit context; never current-context
    namespace="hello",
)

app = App("hello")
web = app.deployment(
    "web",
    image=(
        "docker.io/library/nginx:1.27"
        "@sha256:6784fb0834aa7dbbe12e3d7471e69c290df3e6ba810dc38b34ae33d3c1c05f7d"
    ),
    ports=[80],
    ready=app.probe.http("/", 80),
)
app.service(web, port=80, access=app.access.forward(local=18080, health="/"))

pipeline = Pipeline(app, target, checks=Checks.http(web, "/", expect=200))
```

This prints the Kubernetes manifests and contacts nothing:

```bash
piceli render app.py:app --namespace hello
```

## Plan, approve, apply

With a cluster and its kubeconfig file, review the plan and approve that exact plan:

```bash
piceli deploy app.py:pipeline --plan
piceli deploy app.py:pipeline --approve <combined-hash>
piceli status app.py:pipeline
```

[Getting started](https://docs.pynenc.org/projects/piceli/en/stable/getting_started/index.html) walks through it with a disposable local cluster.

## Good to know

- Piceli only talks to the kubeconfig file and context you name.
- It does not change objects it does not own unless you adopt them, and it never prints secret values.
- An interrupted deploy continues where it stopped, and a failed check can bring the previous release back.
- You can start from [what already runs in a namespace](https://docs.pynenc.org/projects/piceli/en/stable/migrate_from_kubectl.html), or mix in plain YAML.

## Links

[Documentation](https://docs.pynenc.org/projects/piceli/en/stable/) · [Source](https://github.com/pynenc/piceli) · [Issues](https://github.com/pynenc/piceli/issues) · [When to use Piceli](https://docs.pynenc.org/projects/piceli/en/latest/when_to_use.html) · MIT License
