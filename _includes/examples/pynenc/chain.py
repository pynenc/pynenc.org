from pynenc.builder import PynencBuilder
from pynenc.invocation.status import InvocationStatus
from pynenc.trigger.conditions.status import StatusContext
from pynenc.trigger.trigger_builder import TriggerBuilder

app = (
    PynencBuilder()
    .app_id("news")
    .sqlite("./news.db")
    .thread_runner(max_threads=4)
    .build()
)


@app.task
def enrich(article: str, kind: str) -> str:
    return f"{article} with pictures"


def article_of(ctx: StatusContext) -> dict[str, str]:
    return {"article": ctx.arguments.kwargs["article"]}


@app.task(
    triggers=TriggerBuilder()
    .on_status(
        enrich,
        statuses=[InvocationStatus.SUCCESS],
        call_arguments={"kind": "breaking"},
    )
    .with_args_from_status(article_of)
)
def notify(article: str) -> None:
    print(f"push sent for {article}", flush=True)
