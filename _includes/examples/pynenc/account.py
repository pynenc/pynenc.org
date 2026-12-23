import time

from pynenc.builder import PynencBuilder
from pynenc.conf.config_task import ConcurrencyControlType as Mode

app = (
    PynencBuilder()
    .app_id("bank")
    .sqlite("./bank.db")
    .thread_runner(max_threads=8)
    .build()
)


@app.task(
    running_concurrency=Mode.KEYS,
    key_arguments=("account",),
    reroute_on_concurrency_control=True,
)
def transfer(account: str, amount: int) -> tuple[float, float]:
    start = time.time()
    time.sleep(0.4)  # the bank allows one call per account
    return start, time.time()
