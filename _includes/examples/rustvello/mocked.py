from rustvello import App, TaskLanguage

# In your own tests: RUSTVELLO__DEV_MODE_FORCE_SYNC=true pytest
app = App("shop", dev_mode_force_sync=True)


@app.foreign_task(TaskLanguage.Rust, module="shop")
def price(sku: str) -> int: ...  # the code is in a Rust worker


def checkout(sku: str) -> int:
    return price(sku).result() + 5  # 5 for the delivery


def test_checkout() -> None:
    with app.mock(price, returns=42) as calls:
        assert checkout("kiwi") == 47
    assert calls == [{"sku": "kiwi"}]


if __name__ == "__main__":
    test_checkout()
    print("passed, without a worker and without Rust")
