from pynenc.builder import PynencBuilder

app = (
    PynencBuilder()
    .app_id("orders")
    .sqlite("./orders.db")
    .thread_runner(max_threads=4)
    .build()
)


@app.task
def charge(order: str) -> str:
    print("card charged", flush=True)
    return f"{order} paid"


@app.workflow(max_retries=1, retry_for=(ConnectionError,))
def place_order(order: str) -> str:
    print("workflow started", flush=True)
    paid = place_order.wf.root.execute_task(charge, order).result
    if place_order.invocation.num_retries == 0:
        raise ConnectionError("shipping did not answer")
    return paid
