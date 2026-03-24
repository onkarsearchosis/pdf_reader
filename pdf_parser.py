import frappe
import pdfplumber
import os


@frappe.whitelist()
def extract_pdf_data(file_url):
    try:
        # File path resolve
        if file_url.startswith("/files/"):
            file_path = frappe.get_site_path("public", file_url.lstrip("/"))
        else:
            file_path = frappe.get_site_path(file_url.lstrip("/"))

        if not os.path.exists(file_path):
            return {"error": "File not found"}

        # Read PDF
        with pdfplumber.open(file_path) as pdf:
            text = ""
            for page in pdf.pages:
                text += page.extract_text() or ""

        data = {}

        # 🔥 SAME OCR STYLE MAPPING
        if "Delivery Note No.:" in text:
            parts = text.split("Delivery Note No.:")
            if len(parts) > 1:
                val = parts[1].strip().split('\n')[0].strip().split(' ')[0]
                data["delivery_note"] = val

        return data

    except Exception as e:
        frappe.log_error("PDF Reader Error", str(e))
        return {"error": str(e)}


@frappe.whitelist()
def create_material_plan_from_pdf(file_url, subject=None):
    try:
        # 🔥 Reuse parser
        data = extract_pdf_data(file_url)

        if not data or data.get("error"):
            return {"status": "error", "message": "Parsing failed"}

        # 🔥 Create Material Plan
        doc = frappe.new_doc("Material Plan")
        doc.company = "Nisshinbo Comprehensive Precision Machining"

        if subject:
            doc.description = subject  # Email subject

        doc.delivery_note_no1 = data.get("delivery_note")

        doc.insert(ignore_permissions=True)
        frappe.db.commit()

        return {
            "status": "success",
            "name": doc.name,
            "delivery_note": data.get("delivery_note")
        }

    except Exception as e:
        frappe.log_error("Material Plan Creation Error", str(e))
        return {"status": "error", "message": str(e)}
