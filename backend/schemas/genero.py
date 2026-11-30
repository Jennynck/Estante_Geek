from pydantic import BaseModel, ConfigDict

class GeneroResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    categoria: str
