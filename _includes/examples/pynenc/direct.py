from pynenc.builder import PynencBuilder

app = (
    PynencBuilder()
    .app_id("reports")
    .sqlite("./reports.db")
    .thread_runner(max_threads=4)
    .build()
)


@app.direct_task(
    # one call per month, then one list again
    parallel_func=lambda args: [([m],) for m in args["months"]],
    aggregate_func=lambda parts: [x for part in parts for x in part],
)
def report(months: list[str]) -> list[str]:
    return [f"{month}: ready" for month in months]
