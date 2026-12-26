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