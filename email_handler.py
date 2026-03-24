import frappe
from pdf_reader.pdf_parser import create_material_plan_from_pdf


def check_new_emails():
    emails = frappe.get_all(
        "Communication",
        filters={
            "communication_type": "Email",
            "sent_or_received": "Received",
            "read_status": 0
        },
        fields=["name", "subject"]
    )

    for mail in emails:
        try:
            comm_doc = frappe.get_doc("Communication", mail.name)

            files = frappe.get_all(
                "File",
                filters={
                    "attached_to_doctype": "Communication",
                    "attached_to_name": mail.name
                },
                fields=["file_url"]
            )

            for f in files:
                if not f.file_url.endswith(".pdf"):
                    continue

                # 🔥 CALL MAIN FUNCTION
                create_material_plan_from_pdf(
                    file_url=f.file_url,
                    subject=comm_doc.subject
                )

            # ✅ mark email as read (avoid duplicate)
            frappe.db.set_value("Communication", mail.name, "read_status", 1)

        except Exception as e:
            frappe.log_error("Email Processing Error", str(e))
