from pypdf import PdfReader
import sys

if len(sys.argv) < 2:
    print("Usage: extract_pdf_text.py <pdf_path>")
    sys.exit(1)

pdf_path = sys.argv[1]
reader = PdfReader(pdf_path)
text = []
for i, page in enumerate(reader.pages):
    page_text = page.extract_text() or ""
    text.append(f"--- PAGE {i+1} ---\n")
    text.append(page_text)

out_path = pdf_path + ".txt"
with open(out_path, "w", encoding="utf-8") as f:
    f.write("\n".join(text))

print(f"Extracted text written to: {out_path}")