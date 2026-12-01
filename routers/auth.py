from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from auth_utils import create_access_token, get_password_hash, verify_password
from database import get_async_session
from dependencies import get_current_user
from models import User, UserRole
from schemas_auth import PasswordChange, Token, UserCreate, UserResponse

router = APIRouter(prefix='/auth', tags=['authentication'])


@router.post('/register', response_model=UserResponse, status_code=201)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_async_session)):
    email = str(user_data.email).lower()
    if (await db.execute(select(User).where(User.email == email))).scalar_one_or_none():
        raise HTTPException(400, 'Пользователь с таким email уже существует')
    if (await db.execute(select(User).where(User.nickname == user_data.nickname))).scalar_one_or_none():
        raise HTTPException(400, 'Пользователь с таким никнеймом уже существует')
    user = User(nickname=user_data.nickname, email=email,
                hashed_password=get_password_hash(user_data.password), role=UserRole.USER)
    db.add(user)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(400, 'Email или никнейм уже занят') from None
    await db.refresh(user)
    return user


@router.post('/login', response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_async_session)):
    user = (await db.execute(select(User).where(User.email == form_data.username.strip().lower()))).scalar_one_or_none()
    if user is None or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(401, 'Неверный email или пароль', headers={'WWW-Authenticate': 'Bearer'})
    return {'access_token': create_access_token({'sub': str(user.id), 'role': user.role.value}), 'token_type': 'bearer'}


@router.get('/me', response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.patch('/change-password', response_model=dict)
async def change_password(data: PasswordChange, current_user: User = Depends(get_current_user),
                          db: AsyncSession = Depends(get_async_session)):
    if not verify_password(data.old_password, current_user.hashed_password):
        raise HTTPException(400, 'Неверный старый пароль')
    current_user.hashed_password = get_password_hash(data.new_password)
    await db.commit()
    return {'message': 'Пароль успешно изменен'}
