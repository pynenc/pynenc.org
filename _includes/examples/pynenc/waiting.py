from pynenc.builder import PynencBuilder

app = (
    PynencBuilder()
    .app_id("kitchen")
    .sqlite("./kitchen.db")
    .thread_runner(max_threads=2)
    .build()
)


@app.task
def cook(level: int) -> int:
    """Every dish needs another dish first."""
    if level == 1:
        return 1
    # waiting here frees the slot
    return 1 + cook(level - 1).result
