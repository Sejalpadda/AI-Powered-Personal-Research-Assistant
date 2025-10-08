import os
import PyPDF2

def fetch_pdf_text(pdf_folder="data", max_pages=3):
    text = ""
    for file in os.listdir(pdf_folder):
        if file.endswith(".pdf"):
            path = os.path.join(pdf_folder, file)
            try:
                with open(path, "rb") as f:
                    reader = PyPDF2.PdfReader(f)
                    for i, page in enumerate(reader.pages):
                        if i >= max_pages:
                            break
                        text += page.extract_text() + "\n"
            except Exception as e:
                print(f"PDF read error ({file}):", e)
    return text.strip()
