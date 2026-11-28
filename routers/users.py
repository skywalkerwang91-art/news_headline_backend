from fastapi import APIRouter, Depends, Query,HTTPException
from config.db_conf import get_database
from sqlalchemy.ext.asyncio import AsyncSession
from schemas.users import UserRequest,UserAuthResponse,UserInfoResponse
from curd import users
from models.users import User
from utils.response import success_response 
from utils.auth import get_current_user
router=APIRouter(prefix="/api/user", tags=["users"])

@router.post("/register")
async def register(userdata: UserRequest, db: AsyncSession = Depends(get_database)):
    existing_user = await users.get_user_by_username(db, userdata.username)
    if existing_user:
        raise HTTPException(status_code=400, detail="用户名已存在")
    user = await users.create_user(db, userdata)
    token = await users.create_token(db, user.id)
    '''return{
        "code": 200,
        "message": "注册成功",
        "data":{
            "token": token,
            "userInfo":{
                "id":user.id,
                "username":user.username,
                "bio":user.bio,
                "avatar":user.avatar,
            }
        }
    }'''
    response_data =UserAuthResponse(token=token, user_info=UserInfoResponse.model_validate(user))#model_vadidate方法将orm对象转换为pydantic模型实例
    return success_response(message="注册成功",data=response_data)

@router.post("/login")
async def login(userdata: UserRequest, db: AsyncSession = Depends(get_database)):
    #登录逻辑：验证用户名和密码是否正确，如果正确则返回token和用户信息
    user = await users.authenticate_user(db, userdata.username, userdata.password)
    if not user:
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    token = await users.create_token(db, user.id)
    response_data = UserAuthResponse(token=token, user_info=UserInfoResponse.model_validate(user))
    return success_response(message="登录成功",data=response_data)

@router.get("/info")
async def get_user_info(user: User = Depends(get_current_user)):
    return success_response(message="获取用户信息成功", data=user)


