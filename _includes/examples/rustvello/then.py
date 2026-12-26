from rustvello import App

app = App(backend="sqlite", db_path="./shop.db")


@app.task
def price(sku: str) -> int:
    return {"apple": 3, "kiwi": 5, "melon": 9}[sku]


@app.task
def add_up(prices: list[int]) -> int:
    return sum(prices)


@app.task
def receipt(amount: int, email: str) -> str:
    return f"{amount} EUR, sent to {email}"


if __name__ == "__main__":
    # nothing runs yet, and all of it is already stored
    basket = [price(sku) for sku in ("apple", "kiwi", "melon")]
    total = app.when_all(basket).then(add_up)
    sent = total.then(receipt, email="ana@example.org")
    print("before:", sent.status)

    app.run(num_workers=1, block=False)
    print("after: ", sent.result(timeout=30))
    app.stop()
