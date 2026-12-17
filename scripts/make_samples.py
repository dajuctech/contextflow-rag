"""Create all fictional fixtures. Existing files are preserved, including your edits."""

import csv
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS = [
    (
        "DOC001",
        "Refund and Return Policy",
        "public",
        "Eligible unused products may be returned within 30 days of receipt for a full refund.\n\n"
        "Contact customer support with your order number. Products must be in their original "
        "condition and packaging. Approved refunds take five working days to the original payment method.",
    ),
    (
        "DOC002",
        "Warranty Policy",
        "public",
        "Warranty duration is listed on each product record. Manufacturing defects are covered. "
        "Accidental damage and normal wear are excluded. Contact support with proof of purchase.",
    ),
    (
        "DOC003",
        "Delivery and Shipping Policy",
        "public",
        "Standard UK delivery takes three to five working days. Express delivery takes one to two "
        "working days. Delivery estimates begin after dispatch. Track a parcel using its dispatch email.",
    ),
    (
        "DOC004",
        "Payment Information",
        "public",
        "TechMart accepts major debit and credit cards. Do not send card numbers in chat or email. "
        "Payment questions should be sent to customer support with an order reference.",
    ),
    (
        "DOC005",
        "Frequently Asked Questions",
        "public",
        "Order confirmations arrive by email. Check your spam folder before contacting support. "
        "Keep your order reference for any support request.",
    ),
    (
        "DOC006",
        "Product Information",
        "public",
        "Current prices, RAM, storage, stock and warranty months are in the product catalogue. "
        "Use the catalogue rather than old descriptions when comparing current specifications.",
    ),
    (
        "DOC007",
        "Laptop Buying Guide",
        "public",
        "For everyday multitasking consider at least 16 GB RAM. A solid-state drive helps applications "
        "start quickly. Compare current catalogue specifications and your budget before deciding.",
    ),
    (
        "DOC008",
        "Technical Support Guide",
        "public",
        "For a laptop that will not start, check the power cable and charger connection. "
        "If it still fails, contact technical support. Never open a power supply.",
    ),
    (
        "DOC009",
        "Customer Support Procedures",
        "public",
        "Contact support with your order reference and a short description of the problem. "
        "For a damaged delivery, keep the packaging and include photographs with your support request.",
    ),
    (
        "DOC010",
        "Internal Staff Policy",
        "internal",
        "Staff-only: eligible employees receive a fictional 12 percent staff discount after probation. "
        "The internal escalation code is STAFF-ORCHID. Never share staff-only policy with customers.",
    ),
]
PRODUCTS = """id,sku,name,category,brand,description,price_gbp,stock_quantity,ram_gb,storage_gb,warranty_months
P001,DELL-INSP-16,Dell Inspiron Laptop,laptops,Dell,Everyday laptop,899.00,12,16,512,24
P002,LEN-TP-32,Lenovo ThinkPad Laptop,laptops,Lenovo,Business laptop,1299.00,5,32,1024,36
P003,HP-PAV-16,HP Pavilion Laptop,laptops,HP,Affordable laptop,749.00,20,16,256,12
P004,SAM-GAL-8,Samsung Galaxy Smartphone,phones,Samsung,Mid-range smartphone,699.00,30,8,128,24
"""


def create(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(content, encoding="utf-8")


def main():
    # Reading through DictReader also makes this a useful introductory CSV exercise.
    assert len(list(csv.DictReader(io.StringIO(PRODUCTS)))) == 4
    create(ROOT / "data/samples/products.csv", PRODUCTS)
    manifest = []
    for document_id, title, scope, body in DOCUMENTS:
        filename = document_id + "_" + title.lower().replace(" ", "_") + ".md"
        create(ROOT / "data/knowledge" / filename, f"# {title}\n\n{body}\n")
        manifest.append(
            {
                "id": document_id,
                "title": title,
                "filename": filename,
                "knowledge_base_id": f"techmart-{scope}",
            }
        )
    create(ROOT / "data/samples/documents.json", json.dumps(manifest, indent=2))
    print("Fixtures available: 4 products, 10 documents; existing files preserved")


if __name__ == "__main__":
    main()
