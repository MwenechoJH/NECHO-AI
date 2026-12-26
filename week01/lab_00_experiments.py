from pydantic import BaseModel, ConfigDict
from typing import Literal
class User(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    name:str
    age:Literal[19, 20, 21]

user = User(name="Mwenecho", age=20)
print(user.name)

User.model_validate({"name": "Mwenecho", "age":20})
print(User.model_json_schema())