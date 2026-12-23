from cistell import ConfigBase, ConfigField


class ConfigRedis(ConfigBase):
    redis_host = ConfigField("localhost")


class ConfigQueue(ConfigBase):
    queue_timeout = ConfigField(24.0)


class ConfigAll(ConfigQueue, ConfigRedis):
    """Both, each with its own names."""


if __name__ == "__main__":
    print(ConfigAll().explain())
