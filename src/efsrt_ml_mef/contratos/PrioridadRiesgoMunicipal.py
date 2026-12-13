from pydantic import BaseModel, ConfigDict, Field


class PrioridadRiesgoMunicipal(BaseModel):
    model_config = ConfigDict(extra="forbid")
    year: int
    quarter: int = Field(ge=1, le=3)
    national_rank: int = Field(ge=1)
    executor_code: str
    executor_name: str
    department_code: str | None = None
    department: str | None = None
    province_code: str | None = None
    province: str | None = None
    district_code: str | None = None
    district: str | None = None
    risk_score: float = Field(ge=0, le=1)
    initial_budget: float = Field(ge=0)
    accrued_amount: float
    execution_progress: float | None = None
    quarterly_execution: float
    execution_acceleration: float | None = None
    months_with_records: int = Field(ge=0, le=3)
    coverage_warning: str | None = None
