from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.product import Product
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductCreate, ProductUpdate


class ProductService:
    def __init__(self, db: Session):
        self.products = ProductRepository(db)
        self.db = db

    def list_products(self, name: str | None = None) -> list[Product]:
        return self.products.list(name=name)

    def create_product(
        self,
        data: ProductCreate,
        imagen: str | None = None,
    ) -> Product:
        product = self.products.create(
            Product(
                nombre=data.nombre,
                precio=data.precio,
                activo=data.activo,
                imagen=imagen,
            )
        )
        self.db.commit()
        return product

    def update_product(self, product_id: int, data: ProductUpdate) -> Product:
        product = self._get_product_or_404(product_id)
        update_data = data.model_dump(exclude_unset=True)
        product = self.products.update(product, update_data)
        self.db.commit()
        return product

    def delete_product(self, product_id: int) -> None:
        product = self._get_product_or_404(product_id)
        self.products.delete(product)
        self.db.commit()

    def _get_product_or_404(self, product_id: int) -> Product:
        product = self.products.get(product_id)
        if not product:
            raise NotFoundError("Producto no encontrado")
        return product
