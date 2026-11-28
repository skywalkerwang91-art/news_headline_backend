from config.cache_conf import get_cache, set_cache, get_json_cache
from typing import Any,List,Dict, Optional

CATEGORIES_KEY = "news:categories"
NEWS_LIST_PREFIX = "news_list:"

# 读取缓存-新闻分类
async def get_cached_categories():
    return await get_json_cache(CATEGORIES_KEY)


# 写入缓存-新闻分类 key = news:categories + 分类数据 + 过期时间
# 分类、配置 7200；列表： 600； 详情： 1800；验证码：120 -- 数据越稳定，缓存越持久
# 避免所有key同时过期 引起缓存雪崩
async def set_categories_cache(data:List[Dict[str, Any]], expire:int=3600):
    await set_cache(CATEGORIES_KEY, data, expire)

# 读取缓存-新闻列表 key = news_list:分类id:页码:每页数量
async def get_cache_news_list(category_id: Optional[int], page: int, size: int):
    category_part = category_id if category_id is not None else "all"
    key = f"{NEWS_LIST_PREFIX}{category_part}:{page}:{size}"
    return await get_json_cache(key) 

#写入缓存-新闻列表 key = news_list:分类id:页码:每页数量  + 列表数据 + 过期时间
async def set_cache_news_list(category_id:Optional[int],page:int,size:int,news_list:List[Dict[str, Any]],expire:int=3600):   
    category_part=category_id if category_id is not None else "all"
    key=f"{NEWS_LIST_PREFIX}{category_part}:{page}:{size}"
    return await set_cache(key,news_list,expire)

