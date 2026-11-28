from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

#用户请求数据模型
class UserRequest(BaseModel):
    username: str
    password: str

# 用户信息基础数据模型
class UserInfoBase(BaseModel):
    nickname: Optional[str] = Field(None, max_length=50, description="昵称")
    avatar: Optional[str] = Field(None, max_length=255, description="头像URL")
    gender: Optional[str] = Field(None, max_length=10, description="性别")
    bio: Optional[str] = Field(None, max_length=500, description="个人简介")

#
class UserInfoResponse(UserInfoBase):
    id:int
    username:str 
    model_config = ConfigDict(
            from_attributes=True,  # 允许从orm对象属性中获取数据   
        ) 
    

class UserAuthResponse(BaseModel):
    token: str
    user_info: UserInfoResponse=Field(..., alias="userInfo")
    #模型类配置
    model_config = ConfigDict(
        populate_by_name=True,#alias字段名映射到属性名
        from_attributes=True,  # 允许从orm对象属性中获取数据   
    )
class UserInfoUpdateRequest(BaseModel):
    nickname:str=None
    avatar:str=None
    gender:str=None
    bio:str=None
    phone:str=None
