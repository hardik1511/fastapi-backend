from typing import List, Optional
from sqlmodel import SQLModel, Field, Relationship

# 1. The Item Model (Updated)
class Item(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    price: float
    is_offer: Optional[bool] = None
    
    # The Foreign Key: Links to the 'user.id' column
    owner_id: Optional[int] = Field(default=None, foreign_key="user.id")
    
    # The Relationship: Lets us do 'item.owner' in Python to get the User object
    owner: Optional["User"] = Relationship(back_populates="items")

# 2. The User Model (Updated)
class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    hashed_password: str
    
    # The Relationship: Lets us do 'user.items' to get a list of items
    items: List["Item"] = Relationship(back_populates="owner")