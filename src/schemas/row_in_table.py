from pydantic import BaseModel


class OneRow(BaseModel):
    name:str = '-'
    price:str = '-'
    id:str = '-'
    url:str = '-'
