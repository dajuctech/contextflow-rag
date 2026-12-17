import csv
import json
from decimal import Decimal
from pathlib import Path

from sqlalchemy import text

from contextflow_rag.core.types import ROLES
from contextflow_rag.database.connection import get_engine

ROOT = Path(__file__).resolve().parents[1]


def seed():
    with (ROOT / "data/samples/products.csv").open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {
            "id",
            "sku",
            "name",
            "category",
            "brand",
            "description",
            "price_gbp",
            "stock_quantity",
            "ram_gb",
            "storage_gb",
            "warranty_months",
        }
        if set(reader.fieldnames or []) != required:
            raise ValueError("Product CSV columns do not match the fixture contract")
        products = list(reader)
    for product in products:
        product["price_gbp"] = Decimal(product["price_gbp"])
        for field in ("stock_quantity", "ram_gb", "storage_gb", "warranty_months"):
            product[field] = int(product[field])
        if (
            product["price_gbp"] < 0
            or min(
                product[f] for f in ("stock_quantity", "ram_gb", "storage_gb", "warranty_months")
            )
            < 0
        ):
            raise ValueError("Negative product value")
    manifest = json.loads((ROOT / "data/samples/documents.json").read_text(encoding="utf-8"))
    with get_engine().begin() as connection:
        for role in ROLES:
            connection.execute(text("INSERT IGNORE INTO roles (id) VALUES (:role)"), {"role": role})
            connection.execute(
                text("""
                INSERT IGNORE INTO users (id, role) VALUES (:id, :role)
            """),
                {"id": role + "-demo", "role": role},
            )
        for scope in ("public", "internal"):
            kb = f"techmart-{scope}"
            connection.execute(
                text("""
                INSERT IGNORE INTO knowledge_bases (id, name, visibility)
                VALUES (:id, :name, :scope)
            """),
                {"id": kb, "name": f"TechMart {scope.title()} Knowledge", "scope": scope},
            )
            for role in ROLES:
                read = scope == "public" or role in {"employee", "knowledge_manager", "admin"}
                write = role in {"knowledge_manager", "admin"}
                # Never re-grant a permission that an administrator deliberately revoked.
                connection.execute(
                    text("""
                    INSERT IGNORE INTO document_permissions
                    (knowledge_base_id, role, can_read, can_write) VALUES (:kb,:role,:read,:write)
                """),
                    {"kb": kb, "role": role, "read": read, "write": write},
                )
        for product in products:
            connection.execute(
                text("""
                INSERT IGNORE INTO products
                (id,sku,name,category,brand,description,price_gbp,stock_quantity,ram_gb,
                 storage_gb,warranty_months)
                VALUES (:id,:sku,:name,:category,:brand,:description,:price_gbp,:stock_quantity,
                        :ram_gb,:storage_gb,:warranty_months)
            """),
                product,
            )
        for item in manifest:
            connection.execute(
                text("""
                INSERT IGNORE INTO documents
                    (id,knowledge_base_id,title,filename,file_type,category)
                VALUES (:id,:knowledge_base_id,:title,:filename,'md','policy')
            """),
                item,
            )
        for table in ("products", "documents", "knowledge_bases", "document_permissions", "users"):
            # Identifiers are fixed here, never supplied by a request.
            print(table, connection.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar_one())


if __name__ == "__main__":
    seed()
