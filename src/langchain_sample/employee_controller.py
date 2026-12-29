import logging
from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from langchain_sample import service
from langchain_sample.database import get_db
from langchain_sample.logger import setup_logging
from langchain_sample.models import (
    Employee,
    EmployeeCreate,
    EmployeeResponse,
)

app = FastAPI()

DbSession = Annotated[Session, Depends(get_db)]

setup_logging(level=logging.INFO)  # Initialize logging configuration
uvicornlog = logging.getLogger("uvicorn").setLevel(
    logging.INFO
)  # Set Uvicorn log level to INFO
sqllog = logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
log = logging.getLogger(__name__)


@app.post("/save_employee", response_model=EmployeeResponse)
def save_employee(employee: EmployeeCreate, db: DbSession) -> EmployeeResponse:
    log.info(
        "Received employee data id name=%s, salary=%.2f, location=%s",
        employee.name,
        employee.salary,
        employee.location,
    )
    employee_instance = Employee(**employee.model_dump())
    saved_employee = service.save_employee(db, employee_instance)
    return EmployeeResponse.model_validate(saved_employee)
