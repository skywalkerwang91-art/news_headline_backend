from fastapi import Header, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from config.db_conf import get_database
from curd.users import get_user_by_token

#整合 根据token查询并返回当前用户
async def get_current_user(
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_database)
):
    token = authorization.replace("Bearer ", "")
    user = await get_user_by_token(db, token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user
    
    