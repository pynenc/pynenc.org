import json
import urllib.request

from rustvello import App

app = App("shop", backend="sqlite", db_path="./shop.db")


@app.task(max_retries=1)
def charge(order_id: str) -> str:
    raise PermissionError(f"card declined for {order_id}")


def read(url: str) -> dict:
    return json.load(urllib.request.urlopen(url))


if __name__ == "__main__":
    app.run(block=False)
    order = charge("order-7")
    try:
        order.result(timeout=60)
    except RuntimeError as error:
        print(error)
    app.stop()

    server = app.start_monitor(host="127.0.0.1", port=0, log_level="warn")
    base = f"http://{server.address}"
    routes = read(base + "/api/capabilities")["investigation"]
    path = routes["invocation"].replace("{invocation_id}", str(order.id))
    report = read(base + path)
    print([step["status"] for step in report["history"]])
    print(report["error"]["error_type"], "-", report["error"]["message"])
    server.stop()
