from pynenc.builder import PynencBuilder

app = (
    PynencBuilder()
    .app_id("demo")
    .sqlite("./pynenc.db")
    .thread_runner()
    .build()
)


@app.task
def add(x: int, y: int) -> int:
    return x + y
