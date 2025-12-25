from sqlalchemy.orm import Session
from .models import Item
from .schemas import ItemCreate, ItemUpdate

def create_item(db: Session, data: ItemCreate) -> Item:
    item = Item(title=data.title, description=data.description, is_done=data.is_done)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

def list_items(db: Session, skip: int = 0, limit: int = 100) -> list[Item]:
    return db.query(Item).offset(skip).limit(limit).all()

def get_item(db: Session, item_id: int) -> Item | None:
    return db.query(Item).filter(Item.id == item_id).first()

def update_item(db: Session, item: Item, patch: ItemUpdate) -> Item:
    if patch.title is not None:
        item.title = patch.title
    if patch.description is not None:
        item.description = patch.description
    if patch.is_done is not None:
        item.is_done = patch.is_done

    db.add(item)
    db.commit()
    db.refresh(item)
    return item

def delete_item(db: Session, item: Item) -> None:
    db.delete(item)
    db.commit()
