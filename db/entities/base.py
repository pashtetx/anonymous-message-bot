from typing import Self, List, Any, Dict
from pymongo.collection import Collection, ObjectId

import random

class BaseEntity:

    fields: List[str]

    def get_allowed_fields(self) -> Dict[str, Any]:
        result = dict()
        for field in self.fields:
            result.update({field:getattr(self, field)})
        return result

    @classmethod
    async def get_by_id(_class, collection: Collection, id: ObjectId) -> Self:
        result = await collection.find_one({"_id":id})
        print(result)
        if result: return _class(**result)
    
    @classmethod
    async def get_by_params(_class, collection: Collection, params: Dict[str, Any]) -> Self:
        result = await collection.find_one(params)
        if result: return _class(**result)

    @classmethod
    async def random(_class, collection: Collection, excepted: Dict[str, Any] = {}) -> Self:
        result = await collection.find(excepted).to_list()
        if result: return random.choice(result)

    @classmethod
    async def create(_class, collection: Collection, model: Self) -> Self:
        result_id =  ObjectId((await collection.insert_one(model.get_allowed_fields())).inserted_id)
        return await _class.get_by_id(collection, id=result_id)
    
    @staticmethod
    async def delete(collection: Collection, params: Dict[str, Any]) -> None:
        await collection.delete_one(params)

    async def save(self, collection: Collection) -> None:
        return await self.create(collection, self)
    
    async def update(self, collection: Collection, params: Dict[str, Any]) -> None:
        return await collection.update_one(params, {"$set":self.get_allowed_fields()})

    async def create_or_get(self, collection: Collection, params: Dict[str, Any]) -> Self:
        result = await self.get_by_params(collection, params)
        if result: return result
        return await self.create(collection, model=self)