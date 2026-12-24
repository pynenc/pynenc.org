import time

from rustvello import App

app = App(backend="sqlite", db_path="./shop.db")


@app.task(max_retries=3)
def price(sku: str) -> int:
    time.sleep(1)  # ask the supplier
    return {"apple": 3, "kiwi": 5, "melon": 9}[sku]


if __name__ == "__main__":
    app.run(num_workers=3, block=False)
    start = time.time()

    # three questions at the same time, and one wait for all answers
    basket = [price(sku) for sku in ("apple", "kiwi", "melon")]
    prices = app.wait_results(basket, timeout=30)

    print(sum(prices), "EUR")
    print("less than 3 seconds:", time.time() - start < 3)
    app.stop()
