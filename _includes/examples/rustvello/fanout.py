from rustvello import App

app = App(backend="sqlite", db_path="./shop.db")


@app.task(max_retries=3)
def price(sku: str) -> int:
    return {"apple": 3, "kiwi": 5, "melon": 9}[sku]


@app.task
def total(results: list[int], currency: str) -> str:
    return f"{sum(results)} {currency}"


@app.task
def receipt(result: int, order_id: str) -> str:
    return f"{order_id} costs {result}"


if __name__ == "__main__":
    app.run(num_workers=3, block=False)

    # all three prices, then one total
    basket = price.submit_many([{"sku": s} for s in ("apple", "kiwi", "melon")])
    print(app.chord(basket, total, currency="EUR").result(timeout=30))

    # one price, then its receipt
    steps = app.chain(price("melon"), (receipt, {"order_id": "order-7"}))
    print(steps.result(timeout=30))
    app.stop()
