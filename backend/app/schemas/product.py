from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.models.product import Product


ProductName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=120),
]


class ProductCreate(BaseModel):
    nombre: ProductName
    precio: float = Field(ge=0, le=999999.99)
    activo: bool = True


class ProductUpdate(BaseModel):
    nombre: ProductName | None = None
    precio: float | None = Field(default=None, ge=0, le=999999.99)
    activo: bool | None = None

    @model_validator(mode="before")
    @classmethod
    def reject_explicit_nulls(cls, data):
        if isinstance(data, dict):
            null_fields = [field for field, value in data.items() if value is None]
            if null_fields:
                raise ValueError(f"No se admite null en: {', '.join(null_fields)}")
        return data


class ProductOut(BaseModel):
    id: int = Field(serialization_alias="_id")
    nombre: str
    precio: float
    imagen: str | None
    activo: bool

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


def serialize_product(product: Product) -> dict:
    data = ProductOut.model_validate(product).model_dump(by_alias=True)
    data["_id"] = str(data["_id"])
    return data
