from pydantic import BaseModel, ConfigDict, Field, field_validator
from enum import Enum

class AuthorCreate(BaseModel):
    name        : str = Field(..., min_length=2, max_length=100)
    bio         : str | None = None

class AuthorUpdate(BaseModel):
    name        : str | None = Field(default=None, min_length=2, max_length=100)
    bio         : str | None = None

    # this is a validator, whenever it sees someone trying to create
    # an object of this class, it pauses take the data they are trying 
    # to put inside name, and run it through the function below
    
    # Since validaor run before the object is created, we have to use classmethod
    # and need to pass cls instead of self because there is not physical object to be passed yet
    @field_validator("name")
    @classmethod
    def name_cannot_be_null(cls, val: str | None) -> str:
        if val is None:
            raise ValueError("Name cannot be Null")
        return val

class AuthorResponse(BaseModel):
    # since pydantic works with dict(JSON), but the response will
    # be a SQLAlchemy Object, so it cant access it like a key-value dict pair
    # by using ConfigDict, we tell it to tackle the response as an Object and
    # use dot method to get the actual data i.e: Author.name instead of "name"
    model_config = ConfigDict(from_attributes=True)

    id          : int
    name        : str 
    bio         : str | None