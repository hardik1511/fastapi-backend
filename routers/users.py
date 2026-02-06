from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from database import get_session
from models import User
from fastapi.security import OAuth2PasswordRequestForm
from security import get_password_hash, verify_password, create_access_token

router = APIRouter()


@router.post("/users/", response_model=User)
async def create_user(user: User, session: Session = Depends(get_session)):
    # 1. Check if username already exists
    statement = select(User).where(User.username == user.username)
    existing_user = session.exec(statement).first()

    if existing_user:
        raise HTTPException(
            status_code=400, detail="Username already registered")

    print(f"DEBUG: I am hashing this: {user.hashed_password}")
    # 2. Hash the password (CRITICAL STEP)
    # We replace the plain text password with the secure hash
    user.hashed_password = get_password_hash(user.hashed_password)

    # 3. Save to DB
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

@router.post("/token")
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    # 1. Find the user
    statement = select(User).where(User.username == form_data.username)
    user = session.exec(statement).first()

    # 2. Verify user exists AND password is correct
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 3. Create the token
    access_token = create_access_token(data={"sub": user.username})

    # 4. Return the token
    return {"access_token": access_token, "token_type": "bearer"}