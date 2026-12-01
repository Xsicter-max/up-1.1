from sqlalchemy.orm import Session
from app.tasks.models import Task
from app.tasks.schemas import TaskCreateRequest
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

def get_user_tasks(db: Session, user: User) -> list[Task]:
    return (
        db.query(Task)
        .filter(Task.user_id == user.id)
        .order_by(Task.id.desc())
        .all()
    )

def get_user_task(db: Session, user: User, task_id: int) -> Task | None:
    return (
        db.query(Task)
        .filter(Task.id == task_id, Task.user_id == user.id)
        .first()
    )