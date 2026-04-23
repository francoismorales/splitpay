from typing import Generic, TypeVar, Type
from sqlalchemy.orm import Session
from app.database import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    def __init__(self, model: Type[ModelType], db: Session):
        self.model = model
        self.db = db

    def get(self, id: int) -> ModelType | None:
        return self.db.query(self.model).filter(self.model.id == id).first()

    def add(self, obj: ModelType) -> ModelType:
        self.db.add(obj)
        self.db.flush()  # obtener id sin commit
        return obj