import sqlite3
import json
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
DB_FILE = BASE_DIR / "data" / "medicine_catalog.db"
def format_drug_interactions(interactions):
    if not interactions or interactions == "Not available":
        return "Not available"
    try:
        if isinstance(interactions, str):
            interactions = json.loads(interactions)
        drugs = interactions.get("drug", [])
        brands = interactions.get("brand", [])
        effects = interactions.get("effect", [])
        formatted = []
        for index, drug in enumerate(drugs):
            effect = (
                effects[index].capitalize()
                if index < len(effects)
                else "Not specified")
            brand = (
                brands[index].strip()
                if index < len(brands)
                else "")
            item = f"{drug} — {effect} interaction"
            if brand:
                item += f" (Brands: {brand})"
            formatted.append(item)
        return formatted if formatted else "Not available"
    except (json.JSONDecodeError, AttributeError, TypeError):
        return "Interaction information could not be formatted."
def format_side_effects(side_effects):
    if not side_effects or side_effects == "Not available":
        return "Not available"
    if isinstance(side_effects, str):
        effects = side_effects.split(",")
        return [
            effect.strip()
            for effect in effects
            if effect.strip()]
    return side_effects
def get_dosage_form(product_name):
    if not product_name:
        return "Not available"
    name = product_name.lower()
    dosage_forms = {
        "Injection": ["injection", "injectable"],
        "Tablet": ["tablet", "tablets"],
        "Capsule": ["capsule", "capsules"],
        "Syrup": ["syrup"],
        "Suspension": ["suspension"],
        "Syrup": ["syrup"],
        "Drops": ["drops"],
        "Cream": ["cream"],
        "Ointment": ["ointment"],
        "Gel": ["gel"],
        "Powder": ["powder"],
        "Solution": ["solution"],
        "Spray": ["spray"],
        "Lotion": ["lotion"]
    }
    for form, keywords in dosage_forms.items():
        if any(keyword in name for keyword in keywords):
            return form
    return "Not available"
def search_medicine(medicine_name):
    medicine_name = medicine_name.strip()
    if not medicine_name:
        return {
            "success": False,
            "message": "Please enter a medicine name."
        }
    try:
        connection = sqlite3.connect(DB_FILE)
        connection.row_factory = sqlite3.Row
        cursor = connection.cursor()
        search_term = f"%{medicine_name}%"
        cursor.execute("""
            SELECT
                product_name,
                salt_composition,
                manufacturer,
                price,
                category,
                description,
                side_effects,
                drug_interactions
            FROM medicines
            WHERE product_name LIKE ?
               OR salt_composition LIKE ?
               OR manufacturer LIKE ?
            GROUP BY product_name, salt_composition, manufacturer
            ORDER BY
                CASE
                    WHEN LOWER(product_name) = LOWER(?) THEN 1
                    WHEN LOWER(product_name) LIKE LOWER(?) THEN 2
                    ELSE 3
                END
            LIMIT 10
        """, (search_term,search_term,search_term,medicine_name,search_term))
        results = cursor.fetchall()
        connection.close()
        if not results:
            return {
                "success": False,
                "message": "No matching medicine found in Indian medicine database."
            }
        medicines = []
        for row in results:
            medicines.append({
                "name": row["product_name"] or "Not available",
                "dosage_form": get_dosage_form(row["product_name"]),
                "generic_name": row["salt_composition"] or "Not available",
                "manufacturer": row["manufacturer"] or "Not available",
                "price": row["price"] or "Not available",
                "category": row["category"] or "Not available",
                "description": row["description"] or "Not available",
                "side_effects": format_side_effects(
                    row["side_effects"]),
                "drug_interactions": format_drug_interactions(
                    row["drug_interactions"])
        })
        return {
            "success": True,
            "name": medicines[0]["name"],
            "dosage_form": medicines[0]["dosage_form"],
            "generic_name": medicines[0]["generic_name"],
            "manufacturer": medicines[0]["manufacturer"],
            "price": medicines[0]["price"],
            "category": medicines[0]["category"],
            "description": medicines[0]["description"],
            "side_effects": medicines[0]["side_effects"],
            "drug_interactions": medicines[0]["drug_interactions"],
            "medicines": medicines,
            "source": "Indian Medicine Dataset (195,605 records)"
        }
    except sqlite3.Error as error:
        print("Medicine Database Error:", error)
        return {
            "success": False,
            "message": "Unable to access medicine database."
        }
def search_by_salt(salt):
    parts = [p for p in salt.lower().replace(" ", "").split("+") if p]
    if not parts or not all("(" in p for p in parts):
        return []
    column = "LOWER(REPLACE(salt_composition, ' ', ''))"
    where = " AND ".join([f"('+' || {column} || '+') LIKE ?"] * len(parts))
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row
    rows = connection.execute(f"""
        SELECT product_name, salt_composition, manufacturer FROM medicines
        WHERE {where}
          AND LENGTH({column}) - LENGTH(REPLACE({column}, '+', '')) = ?
        GROUP BY product_name, salt_composition, manufacturer
        LIMIT 10
    """, [f"%+{p}+%" for p in parts] + [len(parts) - 1]).fetchall()
    connection.close()
    return [{"name": r["product_name"],
             "generic_name": r["salt_composition"],
             "manufacturer": r["manufacturer"]} for r in rows]