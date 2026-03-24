from pydantic import BaseModel
from typing import Optional

class InvoiceItem(BaseModel):
    description: str
    quantity: float
    unit_price: float
    total: float


class Invoice(BaseModel):
    id: str
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = None
    due_date: Optional[str] = None
    vendor_name: Optional[str] = None
    vendor_email: Optional[str] = None
    client_name: Optional[str] = None
    items: list[InvoiceItem] = []
    subtotal: Optional[float] = None
    tax: Optional[float] = None
    total_amount: Optional[float] = None
    currency: Optional[str] = None


class InvoiceSummary(BaseModel):
    id: str
    invoice_number: Optional[str] = None
    vendor_name: Optional[str] = None
    total_amount: Optional[float] = None
    currency: Optional[str] = None
    invoice_date: Optional[str] = None


class InvoiceListResponse(BaseModel):
    invoices: list[InvoiceSummary]
    count: int