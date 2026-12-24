from pydantic_ai import Agent
from pydantic_ai.messages import ModelResponse, TextPart, ToolCallPart
from pydantic_ai.models.function import FunctionModel

from rustvello import App
from rustvello.pydantic_ai import RustvelloDurability

app = App(backend="sqlite", db_path="./trips.db")


def model(messages, info) -> ModelResponse:  # a stand-in: needs no API key
    print("model call, paid")
    if len(messages) == 1:
        tools = [ToolCallPart("find_hotel"), ToolCallPart("book")]
        return ModelResponse(tools)
    return ModelResponse([TextPart("Casa Azul is booked")])


agent = Agent(
    FunctionModel(model), name="trip", capabilities=[RustvelloDurability()]
)


@agent.tool_plain
async def find_hotel() -> str:
    print("hotel found")
    return "Casa Azul"


@agent.tool_plain
async def book() -> str:
    print("booking")
    if app.current_invocation().num_retries == 0:
        raise ConnectionError("the hotel did not answer")
    return "booked"


@app.workflow(max_retries=2)
async def plan_trip(wish: str) -> str:
    return (await agent.run(wish)).output


if __name__ == "__main__":
    app.run(block=False)
    print(plan_trip("A weekend in Lisbon").result(timeout=60))
    app.stop()
