from rustvello import App

app = App(backend="sqlite", db_path="./shop.db")


@app.task(max_retries=2)
def place_order(order: str, amount: int) -> str:
    return f"{order} charged {amount}"


if __name__ == "__main__":
    app.run(block=False)
    first = place_order.submit_with_key("request-42", order="A-1", amount=10)
    again = place_order.submit_with_key("request-42", order="A-1", amount=10)
    print("same task:", str(first.id) == str(again.id))
    print(again.result(timeout=30))
    app.stop()
