from fastapi import APIRouter, HTTPException,Query
from config.db_conf import get_database
from curd import news
router=APIRouter(prefix="/api/news",tags=["news"])
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
@router.get("/categories")
async def get_categories(skip=0,limit=100,db: AsyncSession = Depends(get_database)): 
    news_categories = await news.get_categories(skip=skip,limit=limit,db=db)
    return{
        "code":200,
        "message":"获取分类成功",
        "data":news_categories
        }
@router.get("/list")
async def get_news_list(
    category_id:int=Query(default=None,alias="categoryId"),
    page:int=1,
    page_size:int=Query(default=10,alias="pageSize",le=100),
    db: AsyncSession = Depends(get_database)
):
    offset = (page - 1) * page_size
    news_list =await news.get_news_list(category_id=category_id,skip=offset,limit=page_size,db=db)
    total_count = await news.get_news_count(category_id=category_id,db=db)
    hasmore = (offset + page_size) < total_count
    return{
        "code":200,
        "message":"获取新闻列表成功",
        "data":{
            "list":news_list,
            "total":total_count,
            "hasMore":hasmore
            
        }
    }
@router.get("/detail")
async def get_news_detail(news_id:int=Query(default=None,alias="newsId"),db: AsyncSession = Depends(get_database)):
    news_detail = await news.get_news_detail(news_id=news_id,db=db)
    related_news = await news.get_related_news(category_id=news_detail.category_id, news_id=news_id, db=db)
    await news.increase_news_views(news_id=news_id, db=db)
    if news_detail:
        return{
            "code":200,
            "message":"success",
            "data":{
                "id":news_detail.id,
                "title":news_detail.title,
                "content":news_detail.content,
                "image":news_detail.image,
                "author":news_detail.author,
                "publishTime":news_detail.publish_time,
                "categoryId":news_detail.category_id,
                "views":news_detail.views,
                "relatedNews":related_news
            }
        }
    else:
        raise HTTPException(status_code=404, detail="新闻不存在")
