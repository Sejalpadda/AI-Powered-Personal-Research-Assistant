from fpdf import FPDF
import os
import re

def format_filename(topic, ext):
    # Create reports directory if not exists
    if not os.path.exists("reports"):
        os.makedirs("reports")

    # Replace spaces/special chars with underscores
    safe_name = re.sub(r'[^a-zA-Z0-9_-]', '_', topic)
    return os.path.join("reports", f"{safe_name}_summary.{ext}")

# ---------------- TXT ----------------
def save_to_txt(text, topic, filename=None):
    if not filename:
        filename = format_filename(topic, "txt")
    with open(filename, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Report saved to {filename}")

# ---------------- MARKDOWN ----------------
def save_to_markdown(text, topic, filename=None):
    if not filename:
        filename = format_filename(topic, "md")
    with open(filename, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Report saved to {filename}")

from fpdf import FPDF
import os
import re

def save_to_pdf(text, topic, filename=None):
    if not filename:
        filename = format_filename(topic, "pdf")

    pdf = FPDF()
    pdf.add_page()

    # Title
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, f"Research Report: {topic}", ln=True, align="C")
    pdf.ln(10)

    # Section: Summary
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Summary:", ln=True)
    pdf.set_font("Arial", size=12)

    # Clean and add text
    text = re.sub(r"[^\x09\x0A\x0D\x20-\x7E]", "", text)
    pdf.multi_cell(0, 10, text)

    pdf.output(filename)
    print(f"📄 Report saved to {filename}")