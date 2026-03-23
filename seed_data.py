"""
Seed Data Script.

Populates the database with realistic master data for demonstration:
  - 3 Products (Product A, B, C)
  - 6 Raw Materials
  - BOM entries linking products to materials
  - 4 Vendors from different countries

Run once after flask db upgrade:
    python seed_data.py
"""

from app import create_app
from app.extensions import db
from app.models.product import Product
from app.models.raw_material import RawMaterial
from app.models.bom import BOM
from app.models.vendor import Vendor


def seed():
    """Execute all seed operations inside an app context."""
    app = create_app("development")

    with app.app_context():
        # ── Guard: skip if already seeded ────────────────────────────────
        if Product.query.count() > 0:
            print("✓ Database already seeded. Skipping.")
            return

        print("⏳ Seeding master data …")

        # ── Products ──────────────────────────────────────────────────────
        products = [
            Product(
                code="PRD-A",
                name="Product A – Industrial Valve",
                description="High-pressure industrial valve for pipeline use",
            ),
            Product(
                code="PRD-B",
                name="Product B – Steel Frame Assembly",
                description="Structural steel frame for machinery enclosures",
            ),
            Product(
                code="PRD-C",
                name="Product C – Chemical Mix Unit",
                description="Blended chemical processing module",
            ),
        ]
        db.session.add_all(products)
        db.session.flush()  # get IDs without committing
        print(f"  ✓ {len(products)} products added")

        # ── Raw Materials ─────────────────────────────────────────────────
        materials = [
            RawMaterial(
                code="RM-001",
                name="Carbon Steel Sheet",
                unit_of_measure="TON",
                description="Cold-rolled carbon steel sheet, 2mm thickness",
            ),
            RawMaterial(
                code="RM-002",
                name="Stainless Steel Rod",
                unit_of_measure="KG",
                description="SS 316L rod, 25mm diameter",
            ),
            RawMaterial(
                code="RM-003",
                name="Industrial Resin",
                unit_of_measure="LTR",
                description="Epoxy resin for composite bonding",
            ),
            RawMaterial(
                code="RM-004",
                name="Copper Wire Spool",
                unit_of_measure="KG",
                description="Bare copper wire, 1.5mm AWG",
            ),
            RawMaterial(
                code="RM-005",
                name="Rubber Gasket Strip",
                unit_of_measure="MTR",
                description="EPDM rubber gasket, 10mm width",
            ),
            RawMaterial(
                code="RM-006",
                name="Bolt & Nut Set M12",
                unit_of_measure="SET",
                description="Hex bolt M12×50mm with matching nut, grade 8.8",
            ),
        ]
        db.session.add_all(materials)
        db.session.flush()
        print(f"  ✓ {len(materials)} raw materials added")

        # ── BOM Entries ───────────────────────────────────────────────────
        bom_entries = [
            # Product A (Valve): Carbon Steel + Rubber Gasket + Bolts
            BOM(
                product_id=products[0].id,
                material_id=materials[0].id,
                quantity_per_unit=0.5,
                unit_of_measure="TON",
            ),
            BOM(
                product_id=products[0].id,
                material_id=materials[4].id,
                quantity_per_unit=2.0,
                unit_of_measure="MTR",
            ),
            BOM(
                product_id=products[0].id,
                material_id=materials[5].id,
                quantity_per_unit=8,
                unit_of_measure="SET",
            ),
            # Product B (Frame): Carbon Steel + SS Rod + Bolts
            BOM(
                product_id=products[1].id,
                material_id=materials[0].id,
                quantity_per_unit=2.0,
                unit_of_measure="TON",
            ),
            BOM(
                product_id=products[1].id,
                material_id=materials[1].id,
                quantity_per_unit=50.0,
                unit_of_measure="KG",
            ),
            BOM(
                product_id=products[1].id,
                material_id=materials[5].id,
                quantity_per_unit=24,
                unit_of_measure="SET",
            ),
            # Product C (Chemical Unit): Resin + Copper Wire + Rubber Gasket
            BOM(
                product_id=products[2].id,
                material_id=materials[2].id,
                quantity_per_unit=10.0,
                unit_of_measure="LTR",
            ),
            BOM(
                product_id=products[2].id,
                material_id=materials[3].id,
                quantity_per_unit=5.0,
                unit_of_measure="KG",
            ),
            BOM(
                product_id=products[2].id,
                material_id=materials[4].id,
                quantity_per_unit=3.0,
                unit_of_measure="MTR",
            ),
        ]
        db.session.add_all(bom_entries)
        print(f"  ✓ {len(bom_entries)} BOM entries added")

        # ── Vendors ───────────────────────────────────────────────────────
        vendors = [
            Vendor(
                name="TechSteel GmbH",
                contact_name="Klaus Werner",
                email="k.werner@techsteel.de",
                phone="+49-30-1234567",
                country="Germany",
                address="Industriestrasse 45, 10117 Berlin, Germany",
            ),
            Vendor(
                name="Gulf Alloys Trading LLC",
                contact_name="Ahmed Al-Rashid",
                email="ahmed@gulfalloys.ae",
                phone="+971-4-9876543",
                country="UAE",
                address="Jebel Ali Free Zone, Dubai, UAE",
            ),
            Vendor(
                name="Polymer Solutions Turkey",
                contact_name="Mehmet Yilmaz",
                email="m.yilmaz@polsol.com.tr",
                phone="+90-212-5551234",
                country="Turkey",
                address="Organized Industrial Zone, Gebze, Kocaeli, Turkey",
            ),
            Vendor(
                name="Eastern Parts Co.",
                contact_name="Li Wei",
                email="liwei@easternparts.cn",
                phone="+86-21-88776655",
                country="China",
                address="Pudong New Area, 200120 Shanghai, China",
            ),
        ]
        db.session.add_all(vendors)
        print(f"  ✓ {len(vendors)} vendors added")

        db.session.commit()
        print("\n✅ Seed complete! Database is ready.")
        print("   Run: python run.py")


if __name__ == "__main__":
    seed()
