from rustvello import App

app = App(backend="sqlite", db_path="./shop.db")


@app.task(
    max_retries=3,
    retry_for=(ConnectionError,),
    retry_delay=0.5,
    timeout=30,
)
def fetch_price(sku: str) -> str:
    attempt = app.current_invocation().num_retries + 1
    if attempt < 3:
        raise ConnectionError("the supplier did not answer")
    return f"{sku} costs 5, found on attempt {attempt}"


if __name__ == "__main__":
    app.run(block=False)
    print(fetch_price("kiwi").result(timeout=60))
    app.stop()
