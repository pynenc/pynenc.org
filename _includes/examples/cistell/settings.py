from cistell import ConfigBase, ConfigField


class ConfigShop(ConfigBase):
    TOML_CONFIG_ID = "shop"
    host = ConfigField("127.0.0.1")
    port = ConfigField(8080)
    api_key = ConfigField("", secret=True)


if __name__ == "__main__":
    settings = ConfigShop()
    print(settings.port + 1)  # a number, not text
    print(settings.explain())
