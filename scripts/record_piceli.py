# /// script
# requires-python = ">=3.12"
# dependencies = ["piceli"]
# ///
"""Record the Piceli session the site replays, into _data/piceli_session.json.

It runs the real `piceli apply` against the fake Kubernetes API that ships with
Piceli (piceli.testing), so no cluster is needed. Hashes and paths are shortened.
"""

import copy
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from piceli.testing import FakeAPI, serve, write_kubeconfig

OUT = Path(__file__).resolve().parents[1] / "_data" / "piceli_session.json"
MANIFESTS = """\
apiVersion: v1
kind: ConfigMap
metadata: {name: settings}
data: {LOG_LEVEL: %s}
---
apiVersion: apps/v1
kind: Deployment
metadata: {name: web}
spec:
  replicas: %d
  selector: {matchLabels: {app: web}}
  template:
    metadata: {labels: {app: web}}
    spec: {containers: [{name: web, image: "nginx:%s"}]}
"""
folder = Path(tempfile.mkdtemp())
FLAGS = ["--name", "shop", "--namespace", "shop", "--kubeconfig", "shop.kubeconfig"]
FLAGS += ["--context", "shop", "--transport", "loopback-http"]
steps = []


def apply(*args: str) -> str:
    env = {**os.environ, "HOME": str(folder), "NO_COLOR": "1", "COLUMNS": "100"}
    done = subprocess.run(
        ["piceli", "apply", "shop.yaml", *FLAGS, *args],
        cwd=folder, env=env, capture_output=True, text=True, timeout=60,
    )
    return done.stderr


def plan_hash(text: str) -> str:
    return re.search(r"plan hash: ([0-9a-f]{64})", text)[1]


def keep(name: str, say: str, command: str, text: str) -> None:
    lines = [line.rstrip() for line in text.splitlines()]
    lines = [line for line in lines if not re.match(r"approve with|look at it|\s+applying", line)]
    text = re.sub(r"\b([0-9a-f]{8})[0-9a-f]{56}\b", r"\1…", f"$ {command}\n" + "\n".join(lines))
    text = re.sub(r" \(valid until [^)]*\)", "", text)
    steps.append({"name": name, "say": say, "text": text})


try:
    with serve(FakeAPI(namespace="shop")) as (api, url):
        write_kubeconfig(url, folder / "shop.kubeconfig", context="shop")
        shop = folder / "shop.yaml"
        shop.write_text(MANIFESTS % ("info", 2, "1.27"))
        apply("--approve", plan_hash(apply("--plan")))

        shop.write_text(MANIFESTS % ("debug", 3, "1.28"))
        first = apply("--plan")
        keep("Plan", "Piceli reads the live cluster and lists every field that would change. "
             "The hash stands for exactly this plan.", "piceli apply shop.yaml --plan", first)

        live = copy.deepcopy(api.objects[("Deployment", "web")])
        live["spec"]["replicas"] = 8
        api.put(live)
        keep("Someone edits the cluster", "Meanwhile, somebody scales the same Deployment by hand. "
             "The plan you read is out of date.", "", "")
        steps[-1]["text"] = "# in another terminal, somebody runs\n# kubectl scale deployment/web --replicas 8"

        old = plan_hash(first)
        keep("Approve the old plan", "Piceli notices and writes nothing.",
             f"piceli apply shop.yaml --approve {old}", apply("--approve", old))

        second = apply("--plan")
        keep("Plan again", "The new plan shows what the first one could not: 8 replicas would go down to 3. "
             "Now you can decide.", "piceli apply shop.yaml --plan", second)
        new = plan_hash(second)
        keep("Approve", "This time the cluster is as you saw it, so the plan runs.",
             f"piceli apply shop.yaml --approve {new}", apply("--approve", new))
finally:
    shutil.rmtree(folder)
OUT.write_text(json.dumps(steps, indent=1, ensure_ascii=False) + "\n")
for step in steps:
    print(step["text"], end="\n\n")
