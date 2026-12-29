from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Column, Integer, Numeric, String
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class Employee(Base):
    __tablename__ = "employees"

    emp_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    salary = Column(Numeric(10, 2), nullable=False)
    location = Column(String(100), nullable=False)


# 1. Request Schema (validates incoming JSON from Postman/clients)
class EmployeeCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, examples=["Alice"])
    salary: float = Field(..., gt=0, examples=[85000.00])
    location: str = Field(..., min_length=1, max_length=100, examples=["Chennai"])


# 2. Inner Response Schema (converts SQLAlchemy Employee model to JSON)
class EmployeeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    emp_id: int
    name: str
    salary: float
    location: str
