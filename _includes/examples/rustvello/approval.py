from datetime import timedelta

from rustvello import App, SignalTimeout, workflow_root

app = App(backend="sqlite", db_path="./shop.db")


def ask_manager(order: str) -> None:
    print(f"mail to the manager: refund {order}?")


@app.workflow
def refund(order: str) -> str:
    root = workflow_root()
    root.step("ask", ask_manager, order)
    try:
        answer = root.wait_signal("approval", timeout=timedelta(days=7))
    except SignalTimeout:
        return f"{order}: nobody answered"
    return f"{order}: {'refunded' if answer['ok'] else 'refused'}"


@app.task
def ship(order: str) -> str:
    return f"{order}: shipped"


if __name__ == "__main__":
    app.run(block=False, num_workers=1)  # room for one job at a time
    waiting = refund("order-7")
    print(ship("order-8").result(timeout=60))  # the refund is not in the way
    # From your web app, days later:
    app.send_signal(waiting, "approval", {"ok": True})
    print(waiting.result(timeout=60))
    app.stop()
