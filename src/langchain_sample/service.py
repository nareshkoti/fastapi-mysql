from sqlalchemy.orm import Session

from langchain_sample.models import Employee

# Reusable type alias (cleanest approach across multiple routes)


def save_employee(db: Session, employee: Employee) -> Employee:
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee
