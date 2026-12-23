import time

from rustvello import App

app = App(backend="sqlite", db_path="./shop.db")


@app.task(
    concurrency="keys",
    key_arguments=["customer"],
    running_concurrency=1,
    on_concurrency_limit="wait",
)
def charge(customer: str, amount: int) -> tuple[float, float]:
    start = time.time()
    time.sleep(0.5)  # the payment API allows one call per customer
    return start, time.time()


if __name__ == "__main__":
    app.run(num_workers=4, block=False)
    ana = [charge("ana", 10), charge("ana", 20)]
    bob = charge("bob", 30)

    first, second = sorted(c.result(timeout=30) for c in ana)
    print("ana's charges overlap:", second[0] < first[1])
    print("bob waits for ana:   ", bob.result(timeout=30)[0] > first[1])
    app.stop()
