from pydantic import BaseModel, ConfigDict
from models.base import StatusLeitura
from schemas.obra import ObraCatalogo
from schemas.volume import VolumeResponse

class UsuarioVolumeUpdate(BaseModel):
    lido: bool | None = None

class UsuarioVolumeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    volume: VolumeResponse
    lido: bool

class ChecklistObra(BaseModel):
    obra: ObraCatalogo
    status: StatusLeitura
    total_volumes: int
    lidos: int
    progresso: float
    volumes: list[UsuarioVolumeResponse] = []
