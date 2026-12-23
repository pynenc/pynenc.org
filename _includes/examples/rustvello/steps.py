from rustvello import App, current_step, workflow_root

app = App(backend="sqlite", db_path="./shop.db")


def pay(amount: int, key: str) -> None:
    print("card charged")  # stands for your payment service


def charge_card(order: str, amount: int) -> str:
    pay(amount, key=current_step().key)  # the same key on every attempt
    return f"{order} paid {amount}"


@app.workflow(max_retries=2)
def place_order(order: str, amount: int) -> str:
    print("workflow started")
    paid = workflow_root().step("charge", charge_card, order, amount)
    if app.current_invocation().num_retries == 0:
        raise ConnectionError("shipping did not answer")
    return f"{paid}, shipped"


if __name__ == "__main__":
    app.run(block=False)
    print(place_order("order-7", 10).result(timeout=60))
    app.stop()
