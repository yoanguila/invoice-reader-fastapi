import uuid
import os
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from models import Invoice, InvoiceItem, InvoiceSummary, InvoiceListResponse
from parser import process_invoice
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="Invoice Reader API",
    description="Extract structured data from PDF invoices",
    version="1.0.0"
)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

invoices_store: dict[str, Invoice] = {}


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "invoice-reader-fastapi"}


@app.post("/api/invoices/upload", response_model=Invoice, status_code=201)
async def upload_invoice(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    filepath = os.path.join(UPLOAD_FOLDER, file.filename)

    with open(filepath, "wb") as f:
        f.write(await file.read())

    try:
        raw_data = process_invoice(filepath)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process invoice: {str(e)}")
    finally:
        os.remove(filepath)

    invoice_id = str(uuid.uuid4())
    raw_data.pop("raw_text", None)

    items = [InvoiceItem(**item) for item in raw_data.pop("items", [])]

    invoice = Invoice(id=invoice_id, items=items, **raw_data)
    invoices_store[invoice_id] = invoice

    return invoice


@app.get("/api/invoices", response_model=InvoiceListResponse)
def list_invoices():
    summaries = [
        InvoiceSummary(
            id=inv.id,
            invoice_number=inv.invoice_number,
            vendor_name=inv.vendor_name,
            total_amount=inv.total_amount,
            currency=inv.currency, 
            invoice_date=inv.invoice_date,
        )
        for inv in invoices_store.values()
    ]
    return InvoiceListResponse(invoices=summaries, count=len(summaries))


@app.get("/api/invoices/{invoice_id}", response_model=Invoice)
def get_invoice(invoice_id: str):
    invoice = invoices_store.get(invoice_id)
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice