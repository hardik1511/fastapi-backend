from fastapi import FastAPI, Depends
from pydantic import BaseModel

app = FastAPI()

# --- Shared Logic (Dependency) ---
fake_items_db = [{"item_name": "Foo"}, {"item_name": "Bar"}, {"item_name": "Baz"}]

def get_db():
    print("Fetching database...") # Simulates connection logic
    return fake_items_db

# --- Data Models ---
class Item(BaseModel):
    name: str
    price: float
    is_offer: bool = None

# --- Routes ---
@app.get("/")
async def root():
    return {"message": "Hi!"}

@app.get("/items/{item_id}")
async def read_item(item_id: int):
    return {"item_id": item_id}

@app.post("/items/")
async def create_item(item: Item):
    return item

@app.get("/items-db/")
async def read_items_db(db = Depends(get_db)):
    return db