import logging

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Employee
from app.schemas.employee import EmployeeCreate, EmployeeRead, EmployeeUpdate

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/employees", tags=["employees"])


def commit_employee(
    db: Session, email: str, exclude_employee_id: int | None = None
) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        statement = select(Employee.id).where(Employee.email == email)
        if exclude_employee_id is not None:
            statement = statement.where(Employee.id != exclude_employee_id)
        if db.scalar(statement) is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An employee with this email already exists.",
            ) from exc
        raise


@router.get("", response_model=list[EmployeeRead])
def list_employees(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> list[Employee]:
    statement = select(Employee).order_by(Employee.id).offset(skip).limit(limit)
    return list(db.scalars(statement).all())


@router.post("", response_model=EmployeeRead, status_code=status.HTTP_201_CREATED)
def create_employee(
    employee_data: EmployeeCreate, db: Session = Depends(get_db)
) -> Employee:
    employee = Employee(**employee_data.model_dump())
    db.add(employee)
    commit_employee(db, str(employee.email))
    db.refresh(employee)
    logger.info("Created employee id=%s", employee.id)
    return employee


@router.get("/{employee_id}", response_model=EmployeeRead)
def get_employee(
    employee_id: int = Path(gt=0), db: Session = Depends(get_db)
) -> Employee:
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found."
        )
    return employee


@router.patch("/{employee_id}", response_model=EmployeeRead)
def update_employee(
    employee_data: EmployeeUpdate,
    employee_id: int = Path(gt=0),
    db: Session = Depends(get_db),
) -> Employee:
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found."
        )

    for field, value in employee_data.model_dump(exclude_unset=True).items():
        setattr(employee, field, str(value) if field == "email" else value)

    commit_employee(db, employee.email, exclude_employee_id=employee.id)
    db.refresh(employee)
    logger.info("Updated employee id=%s", employee.id)
    return employee


@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(
    employee_id: int = Path(gt=0), db: Session = Depends(get_db)
) -> Response:
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found."
        )

    db.delete(employee)
    db.commit()
    logger.info("Deleted employee id=%s", employee_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
