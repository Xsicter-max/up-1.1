from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.tasks.models import Task
from app.tasks.schemas import TaskCreateRequest, TaskUpdateRequest
from app.users.models import User


def create_task(db: Session, user: User, data: TaskCreateRequest) -> Task:
    task = Task(
        user_id=user.id,
        title=data.title,
        description=data.description,
        status=data.status,
        priority=data.priority,
        due_date=data.due_date,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_user_tasks(
    db: Session,
    user: User,
    status: str | None = None,
    priority: str | None = None,
    search: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> tuple[list[Task], int]:
    query = db.query(Task).filter(Task.user_id == user.id)

    if status is not None:
        query = query.filter(Task.status == status)
    if priority is not None:
        query = query.filter(Task.priority == priority)
    if search is not None:
        query = query.filter(Task.title.ilike(f"%{search}%"))

    total = query.count()

    tasks = (
        query.order_by(Task.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return tasks, total


def get_user_task(db: Session, user: User, task_id: int) -> Task | None:
    return (
        db.query(Task)
        .filter(Task.id == task_id, Task.user_id == user.id)
        .first()
    )


def update_task(db: Session, task: Task, data: TaskUpdateRequest) -> Task:
    update_data = data.model_dump(exclude_unset=True)
    
    if not update_data:
        raise ValueError("empty_patch")

    for field, value in update_data.items():
        setattr(task, field, value)

    task.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task) -> None:
    db.delete(task)
    db.commit()