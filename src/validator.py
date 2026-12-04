from typing import Literal

from pydantic import BaseModel, Field


class MachineInput(BaseModel):
    name: str = Field(
        min_length=1,
        pattern=r"^[A-Za-z0-9][A-Za-z0-9-]*$",
    )
    os: Literal["Ubuntu", "CentOS" , "Arch"]
    cpu: str = Field(pattern=r"^[1-9][0-9]*vCPU$")
    ram: str = Field(pattern=r"^[1-9][0-9]*GB$")


def validate_instance(data):
    return MachineInput.model_validate(data)
