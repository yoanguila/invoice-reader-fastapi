import pdfplumber
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()


def extract_text_from_pdf(pdf_path: str) -> str:
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text.strip()


def extract_text_from_pdf(pdf_path: str) -> str:
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text.strip()


def parse_invoice_with_ai(raw_text: str) -> dict:
    prompt = f"""You are an invoice parser. Extract the following fields from the invoice text below.
Return ONLY a valid JSON object with these exact keys:
- invoice_number (string)
- invoice_date (string, format YYYY-MM-DD if possible)
- due_date (string, format YYYY-MM-DD if possible, null if not found)
- vendor_name (string)
- vendor_email (string, null if not found)
- client_name (string, null if not found)
- items (array of objects with keys: description, quantity, unit_price, total)
- subtotal (float, null if not found)
- tax (float, null if not found)
- total_amount (float)
- currency (string, infer from country context: NZD for New Zealand, AUD for Australia, USD for USA, EUR for Europe, AED for UAE - do not default to USD if another currency is evident)

If a field is not found, use null. Do not include any explanation or markdown, only the JSON.

Invoice text:
{raw_text}"""
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )

    raw_response = response.choices[0].message.content.strip()

    return json.loads(raw_response)


def process_invoice(pdf_path: str) -> dict:
    raw_text = extract_text_from_pdf(pdf_path)

    if not raw_text:
        raise ValueError("No text could be extracted from the PDF")

    invoice_data = parse_invoice_with_ai(raw_text)
    invoice_data["raw_text"] = raw_text

    return invoice_data
