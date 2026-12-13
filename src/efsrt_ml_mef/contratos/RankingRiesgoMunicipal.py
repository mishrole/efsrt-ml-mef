from pydantic import BaseModel, ConfigDict, Field

from efsrt_ml_mef.contratos.PrioridadRiesgoMunicipal import PrioridadRiesgoMunicipal

class RankingRiesgoMunicipal(BaseModel):
    model_config = ConfigDict(extra="forbid")
    year: int
    quarter: int = Field(ge=1, le=3)
    requested_top_k: int = Field(ge=1)
    total_municipalities: int = Field(ge=0)
    model_name: str
    priorities: list[PrioridadRiesgoMunicipal]
