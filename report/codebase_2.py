from typing import Optional, List
from fastapi import FastAPI, Depends, HTTPException
from sqlmodel import SQLModel, Field, create_engine, Session, select

# 1. Database Setup
sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(sqlite_url, echo=True)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

# 2. The Model (Table)
class Item(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    price: float
    is_offer: Optional[bool] = None

# 3. The App
app = FastAPI()

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

@app.get("/")
async def root():
    return {"message": "Hi!"}

# --- CRUD Routes ---

# Create
@app.post("/items/", response_model=Item)
async def create_item(item: Item, session: Session = Depends(get_session)):
    session.add(item)
    session.commit()
    session.refresh(item)
    return item

# Read (All)
@app.get("/items/", response_model=List[Item])
async def read_items(session: Session = Depends(get_session)):
    items = session.exec(select(Item)).all()
    return items

# Read (One)
@app.get("/items/{item_id}", response_model=Item)
async def read_item(item_id: int, session: Session = Depends(get_session)):
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

# Update
@app.patch("/items/{item_id}", response_model=Item)
async def update_item(item_id: int, item: Item, session: Session = Depends(get_session)):
    db_item = session.get(Item, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    # Update fields
    db_item.name = item.name
    db_item.price = item.price
    db_item.is_offer = item.is_offer
    
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item

# Delete
@app.delete("/items/{item_id}")
async def delete_item(item_id: int, session: Session = Depends(get_session)):
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    session.delete(item)
    session.commit()
    return {"message": "Item deleted successfully"}