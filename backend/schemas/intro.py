from pydantic import BaseModel, ConfigDict


class IntroIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    abierta: bool
