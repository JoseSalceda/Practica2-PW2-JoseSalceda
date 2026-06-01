from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.product import Product


class ProductRepository:
    def __init__(self, db: Session):
        self.db = db

    def list(self, name: str | None = None) -> list[Product]:
        statement = select(Product).order_by(Product.id)
        if name:
            statement = statement.where(Product.nombre.ilike(f"%{name}%"))
        return list(self.db.scalars(statement).all())

    def get(self, product_id: int) -> Product | None:
        return self.db.get(Product, product_id)

    def create(self, product: Product) -> Product:
        self.db.add(product)
        self.db.flush()
        self.db.refresh(product)
        return product

    def update(self, product: Product, data: dict) -> Product:
        for field, value in data.items():
            setattr(product, field, value)
        self.db.flush()
        self.db.refresh(product)
        return product

    def delete(self, product: Product) -> None:
        self.db.delete(product)
        self.db.flush()
