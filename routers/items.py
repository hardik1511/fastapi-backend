from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select, desc
from database import get_session
from models import Item, User
from dependencies import get_current_user
# Instead of app = FastAPI(), we use a Router
router = APIRouter()


@router.post("/items/", response_model=Item)
async def create_item(
    item: Item,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    print(f"User {current_user.username} is adding an item.")

    item.owner_id = current_user.id

    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.get("/items/", response_model=List[Item])
async def read_items(
        session: Session = Depends(get_session),
        offset: int = 0,
        limit: int = 100,
        max_price: Optional[float] = None,
        sort_price_desc: bool = False
):

    query = select(Item)

    if max_price is not None:
        query = query.where(Item.price <= max_price)

    if sort_price_desc:
        query = query.order_by(desc(Item.price))

    query = query.offset(offset).limit(limit)

    items = session.exec(query).all()
    return items


@router.get("/items/me", response_model=List[Item])
async def read_my_items(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)

):
    return current_user.items


@router.get("/items/{item_id}", response_model=Item)
async def read_item(item_id: int, session: Session = Depends(get_session)):
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@router.patch("/items/{item_id}", response_model=Item)
async def update_item(item_id: int, item: Item, session: Session = Depends(get_session)):
    db_item = session.get(Item, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")

    db_item.name = item.name
    db_item.price = item.price
    db_item.is_offer = item.is_offer

    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item


@router.delete("/items/{item_id}")
async def delete_item(
    item_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    if item.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Not authorized to delete this item."
        )
    session.delete(item)
    session.commit()
    return {"ok": True}
