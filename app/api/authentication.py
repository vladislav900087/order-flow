from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_current_user
from app.models.user import User
from app.schemas.token import Token
from app.schemas.user import UserRead
from app.services import authentication
from app.database import get_db



router = APIRouter(
    prefix='/auth',
    tags=['Authentication']
)





@router.post('/login', response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    try:
        token = await authentication.authenticate_user(
            db=db,
            email=form_data.username,
            password=form_data.password
        )

        return token

    except authentication.InvalidCredentialsException as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc))


@router.get('/me', response_model=UserRead)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user

