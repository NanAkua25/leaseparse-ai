import os
from openai import OpenAI
from PyPDF2 import PdfReader
from dotenv import load_dotenv
import json

load_dotenv()
client = OpenAI()

LEASE_FIELDS = [
    "property_address", "tenant_name", "landlord_name", "base_rent_psf",
    "lease_term_months", "commencement_date", "expiration_date",
    "escalation_clause", "renewal_options", "ti_allowance",
    "operating_expenses", "security_deposit", "assignment_subletting"
]

def extract_text_from_pdf(pdf_file):
    reader = PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text

def parse_lease_with_gpt(lease_text):
    prompt = f"""
    You are a commercial real estate analyst. Extract the following fields from this lease.
    Return ONLY valid JSON. If a field is not found, use null.

    Fields: {LEASE_FIELDS}

    Lease text:
    {lease_text[:12000]} # Truncate for token limits

    JSON:
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini", # Cheap + fast for testing
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0
    )
    return json.loads(response.choices[0].message.content)

def flag_risks(lease_data):
    flags = []
    if lease_data.get("assignment_subletting") and "prohibited" in str(lease_data["assignment_subletting"]).lower():
        flags.append("HIGH RISK: Subletting prohibited")
    if lease_data.get("ti_allowance") is None:
        flags.append("No TI Allowance mentioned")
    if lease_data.get("escalation_clause") and "CPI" in str(lease_data["escalation_clause"]):
        flags.append("Escalation tied to CPI - variable risk")
    return flags