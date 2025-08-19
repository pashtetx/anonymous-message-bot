from pymongo import AsyncMongoClient

async def register_mongo(url: str) -> AsyncMongoClient:
    client = AsyncMongoClient(url)
    await client.aconnect()
    return client