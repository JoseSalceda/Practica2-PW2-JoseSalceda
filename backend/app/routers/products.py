from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import BadRequestError
from app.dependencies import get_db, require_admin
from app.models.user import User
from app.schemas.product import ProductCreate, ProductUpdate, serialize_product
from app.services.product_service import ProductService


router = APIRouter(prefix="/productos", tags=["productos"])


@router.get("")
def list_products(name: str | None = None, db: Session = Depends(get_db)):
    products = ProductService(db).list_products(name=name)
    return [serialize_product(product) for product in products]


def product_create_from_form(
    nombre: str = Form(...),
    precio: float = Form(...),
    activo: bool = Form(True),
) -> ProductCreate:
    try:
        return ProductCreate(nombre=nombre, precio=precio, activo=activo)
    except ValidationError as exc:
        raise RequestValidationError(exc.errors()) from exc


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_product(
    payload: ProductCreate = Depends(product_create_from_form),
    imagen: UploadFile | None = File(None),
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    image_name = await save_upload(imagen)
    product = ProductService(db).create_product(
        data=payload,
        imagen=image_name,
    )
    return serialize_product(product)


@router.put("/{product_id}")
def update_product(
    product_id: int,
    payload: ProductUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    product = ProductService(db).update_product(product_id, payload)
    return serialize_product(product)


@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    ProductService(db).delete_product(product_id)
    return {"message": "Producto eliminado"}


async def save_upload(upload: UploadFile | None) -> str | None:
    if upload is None or not upload.filename:
        return None

    suffix = Path(upload.filename).suffix.lower()
    if suffix not in settings.allowed_image_extensions:
        raise BadRequestError("Extension de imagen no permitida")

    if upload.content_type not in settings.allowed_image_content_types:
        raise BadRequestError("Tipo de imagen no permitido")

    contents = await upload.read()
    if len(contents) > settings.max_upload_size_bytes:
        raise BadRequestError("La imagen supera el tamano maximo permitido")
    if not has_valid_image_signature(contents, suffix):
        raise BadRequestError("Contenido de imagen no valido")

    filename = f"{uuid4().hex}{suffix}"
    target = Path(settings.upload_dir) / filename
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(contents)
    return filename


def has_valid_image_signature(contents: bytes, suffix: str) -> bool:
    if suffix in {".jpg", ".jpeg"}:
        return contents.startswith(b"\xff\xd8\xff")
    if suffix == ".png":
        return contents.startswith(b"\x89PNG\r\n\x1a\n")
    if suffix == ".webp":
        return contents.startswith(b"RIFF") and contents[8:12] == b"WEBP"
    return False
