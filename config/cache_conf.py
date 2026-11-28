import redis.asyncio
import json
from typing import Any
redis_client = redis.asyncio.Redis(
    host="localhost",
    port=6379,
    db=0,
    decode_responses=True  
)

async def get_cache(key:str):
    try:
        value = await redis_client.get(key)
        return value
    except Exception as e:
        print(f"获取缓存失败: {e}")
        return None

async def get_json_cache(key:str):
    try:
        value = await redis_client.get(key)
        if value:
            return json.loads(value)
        return None
    except Exception as e:
        print(f"获取缓存失败: {e}")
        return None
    
async def set_cache(key:str, value:Any, expire:int=3600):
    try:
        if isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=False)
        await redis_client.set(key, value, ex=expire)
    except Exception as e:
        print(f"设置缓存失败: {e}")
        return None
    