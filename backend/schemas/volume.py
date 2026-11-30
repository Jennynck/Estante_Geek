from datetime import date
from pydantic import BaseModel, ConfigDict

class VolumeResponse(BaseModel): # os dados vem das APIs e o usuário só consulta
    model_config = ConfigDict(from_attributes=True)
    id: int
    obras_id: int
    numero_volume: int
    titulo_volume: str
    sinopse: str | None = None
    capa_url: str | None = None
    data_publicacao: date | None = None