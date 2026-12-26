from pydantic import BaseModel, ConfigDict
from typing import Literal
class User(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    name:str
    age:Literal[19, 20, 21]

user = User(name="Mwenecho", age=20)
print(user.name)
user.name = input("Enter User Name:")
if user.name.startswith("M"):
    print("Wow, both names start with M")

if "e" in user.name:
    print("Both our names have e in them")


