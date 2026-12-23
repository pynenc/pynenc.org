# /// script
# requires-python = ">=3.12"
# dependencies = ["cistell"]
# ///
"""Write _data/cistell_sources.json: what Cistell answers for every combination of sources.

The switcher on /cistell/ replays this file, so the page never guesses an answer.
"""

import itertools
import json
import os
import tempfile
from pathlib import Path

from cistell import ConfigBase, ConfigField


class ConfigShop(ConfigBase):
    TOML_CONFIG_ID = "shop"
    host = ConfigField("127.0.0.1")
    port = ConfigField(8080)
    api_key = ConfigField("", secret=True)


OUT = Path(__file__).resolve().parents[1] / "_data" / "cistell_sources.json"
answers = {}
for env, envfile, file, pyproject in itertools.product((0, 1), repeat=4):
    with tempfile.TemporaryDirectory() as folder:
        os.chdir(folder)
        os.environ.pop("CONFIG__CONFIGSHOP__PORT", None)
        os.environ.pop("CONFIG__FILEPATH", None)
        if env:
            os.environ["CONFIG__CONFIGSHOP__PORT"] = "8500"
        if envfile:
            Path("prod.toml").write_text("port = 8400\n")
            os.environ["CONFIG__FILEPATH"] = "prod.toml"
        if file:
            Path("shop.toml").write_text("port = 8300\n")
        if pyproject:
            Path("pyproject.toml").write_text("[tool.shop]\nport = 8200\n")
        settings = ConfigShop(config_filepath="shop.toml") if file else ConfigShop()
        answers[f"{env}{envfile}{file}{pyproject}"] = settings.explain().splitlines()
        os.chdir(OUT.parent)
OUT.write_text(json.dumps(answers, indent=1) + "\n")
print(len(answers), "answers in", OUT)
