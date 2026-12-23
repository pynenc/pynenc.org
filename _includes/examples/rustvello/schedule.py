import time

from rustvello import App

app = App(backend="sqlite", db_path="./shop.db")


@app.task
def report(kind: str) -> None:
    print(f"{kind} report written")


# seconds, minutes, hours, day, month, weekday
every_10s = app.trigger(report).on_cron("*/10 * * * * *")
every_10s.with_args(kind="sales").register()

if __name__ == "__main__":
    app.run(num_workers=2, block=False)
    time.sleep(25)
    app.stop()
