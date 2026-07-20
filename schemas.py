from pydantic import BaseModel


class OrderRequest(BaseModel):
    product_id: str
    qty: int
    amount: float


class ProductRequest(BaseModel):
    name   : str
    qty    : int
    amount : float
