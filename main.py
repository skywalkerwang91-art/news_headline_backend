from fastapi import FastAPI
from routers import news,users
import uvicorn  # 导入uvicorn ASGI服务器
from fastapi.middleware.cors import CORSMiddleware
from utils.exception_handlers import register_exception_handlers# 导入异常处理器注册函数

origins = [
    "http://localhost",
    "http://localhost:8080",
    "http://localhost:3000"
]


app=FastAPI()

register_exception_handlers(app)  # 注册全局异常处理器

app.include_router(news.router)
app.include_router(users.router)  # 将用户路由器包含到应用程序中

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message":"Hello"}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)

