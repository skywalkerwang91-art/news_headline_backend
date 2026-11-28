from fastapi.encoders import jsonable_encoder
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select
from models.news import Category
from models.news import News
from cache.news_cache import get_cached_categories,set_cache_categories


# 获取新闻分类
async def get_categories(db: AsyncSession, skip=0, limit=100):
    # 先尝试从缓存中获取数据
    cached_categories = await get_cached_categories()
    if cached_categories is not None:
        return cached_categories
    
    stmt = select(Category).offset(skip).limit(limit)
    result = await db.execute(stmt)
    categories = result.scalars().all()
    # 写入缓存
    if categories:
        categories = jsonable_encoder(categories)
        await set_cache_categories(categories)

    # 返回数据
    return categories  

# 获取新闻列表
async def get_news_list(db: AsyncSession, category_id:int, skip=0, limit=100):#非默认参数要放在默认参数前面
    stmt = select(News).where(News.category_id == category_id).offset(skip).limit(limit)#statement对象是SQLAlchemy中用于表示SQL查询的对象，它可以包含各种查询条件、排序、分页等信息。
    result = await db.execute(stmt)
    return result.scalars().all()

# 获取新闻总数
async def get_news_count(db: AsyncSession, category_id:int):
    stmt = select(func.count(News.id)).where(News.category_id == category_id)
    result = await db.execute(stmt)
    return result.scalar_one()

# 获取新闻详情
async def get_news_detail(db: AsyncSession, news_id:int):
    stmt = select(News).where(News.id == news_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

# 新闻浏览量 +1
async def increase_news_views(db: AsyncSession, news_id:int):
    stmt = select(News).where(News.id == news_id)
    result = await db.execute(stmt)
    news_item = result.scalar_one_or_none()
    if news_item:
        news_item.views += 1
        await db.commit()
        return news_item
    return None

# 获取相关推荐新闻
async def get_related_news(db: AsyncSession, category_id:int, news_id:int, limit=5):
    stmt = select(News).where(News.category_id == category_id, News.id != news_id).order_by(News.views.desc()).limit(limit)
    result = await db.execute(stmt)
    result_news = result.scalars().all()
    return[{
        "id":news_detail.id,
        "title":news_detail.title,
        "content":news_detail.content,
        "image":news_detail.image,
        "author":news_detail.author,
        "publishTime":news_detail.publish_time,
        "categoryId":news_detail.category_id,
        "views":news_detail.views
    }for news_detail in result_news]