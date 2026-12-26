import json
from typing import Annotated, Literal, Union
from pydantic import (
    BaseModel, 
    ConfigDict, 
    Field, 
    TypeAdapter, 
    ValidationError, 
    field_validator, 
    model_validator,
)

class StrictContract(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

class ReadNoteCall(StrictContract):
    tool: Literal["read_note"]
    path: str = Field(min_length=1, max_length=256)

    @field_validator("path")
    @classmethod
    def block_traversal(cls, value:str)->str:
        if ".." in value or value.startswith("/"):
            raise ValueError("path must be a relative note path without '..'")
        return value

class LogTaskCall(StrictContract):
    tool: Literal["log_task"]
    title: str = Field(min_length=1, max_length=160)
    priority: Literal["low", "normal", "high"] = "normal"
    requires_approval: bool = True

class FetchUrlCall(StrictContract):
    tool: Literal["fetch_url"]
    url: str = Field(min_length=9, max_length=2048)
    @field_validator("url")
    @classmethod
    def security_checker(cls, value:str):
        if not value.startswith("https://"):
            raise ValueError("The url accessed is not secure!")
        return value

ToolCall = Annotated[
    Union[ReadNoteCall, LogTaskCall, FetchUrlCall],
    Field(discriminator="tool")
]

tool_call_adapter = TypeAdapter(ToolCall)


class AgentBudget(StrictContract):
    max_steps: int = Field(default=6, ge=1, le=20)
    max_usd: float = Field(default=0.25, gt=0, le=10.0)

    @model_validator(mode="after")
    def check_step_cost_ratio(self) -> "AgentBudget":
        if self.max_steps > 10 and self.max_usd <0.10:
            raise ValueError("max_usd must be at least 0.10 when max_setps > 10")
        return self


def run_drills() -> None:
    parsed = tool_call_adapter.validate_python(
        {"tool":"read_note", "path": "notes/wee01.md"}
    )
    print("Valid call:", parsed.model_dump(mode="json"))

    try:
        tool_call_adapter.validate_python({"tool": "read_note", "path": "../secrets.txt"})
    except ValidationError as exc:
        print("Blocked traversal: \n", exc.json(indent=2))

    try:
        tool_call_adapter.validate_python(
            {"tool": "log_task", "title": "Ship API", "shell_cmd": "rm -rf /"}
        )
    except ValidationError as exc:
        print("Rejected extra field : \n", exc.json(indent=2))


    budget = AgentBudget(max_steps=6, max_usd=0.05)
    print("valid budget: ", budget.model_dump())

    schema = tool_call_adapter.json_schema()
    print("ToolCall JSON Scheme keys:", list(schema.keys()))
    print(json.dumps(schema, indent=2)[:600])


if __name__ == "__main__":
    run_drills()
