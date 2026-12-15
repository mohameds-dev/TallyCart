from pydantic import BaseModel, Field


KNOWN_UNITS: tuple[str, ...] = ("lb", "ea", "oz", "g", "kg", "ml", "l", "gal", "unit")


class ReceiptItemSchema(BaseModel):
    """Normalized line item extracted from a grocery receipt."""

    item: str = Field(..., min_length=1, description="Product name including key descriptors like 90/10 or organic")
    quantity: float = Field(default=1.0, gt=0)
    unit: str = Field(default="ea", description="Unit of measure such as lb, ea, oz, g, kg, ml, l, gal")
    unit_price: float | None = Field(default=None, ge=0)
    price: float | None = Field(default=None, ge=0)
    tags: list[str] = Field(default_factory=list)


class ReceiptDataSchema(BaseModel):
    """Structured receipt extraction result matching TallyCart ingestion and evaluation schemas."""

    store_name: str | None = None
    store_address: str | None = None
    receipt_datetime: str | None = Field(default=None, description="Timestamp in YYYY-MM-DD HH:MM format when visible")
    currency: str = Field(default="USD", min_length=3, max_length=3)
    items: list[ReceiptItemSchema] = Field(default_factory=list)
    errors: str = ""
