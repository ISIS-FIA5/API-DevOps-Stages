from datetime import date
from typing import Optional
from pydantic import BaseModel, ConfigDict, model_validator


class InternshipBase(BaseModel):
    studentName: str
    companyName: str
    internshipTitle: str
    startDate: date
    endDate: date

    @model_validator(mode="after")
    def verifier_dates(self):
        if self.endDate < self.startDate:
            raise ValueError("endDate doit être postérieure ou égale à startDate")
        return self


class InternshipCreate(InternshipBase):
    id: Optional[int] = None  # la spec met l'id dans le body du POST


class InternshipUpdate(InternshipBase):
    pass


class InternshipOut(InternshipBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


class StatusMessage(BaseModel):
    status: int
    message: str

class ErrorMessage(BaseModel):
    status: int
    error: str