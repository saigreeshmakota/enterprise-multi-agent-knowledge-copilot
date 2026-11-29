
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

# Input text file
input_file = Path("data/documents/it_support_policy.txt")

# Output PDF file
output_file = Path("data/documents/it_support_policy.pdf")

# Load document styles
styles = getSampleStyleSheet()

# Create PDF document
pdf = SimpleDocTemplate(
    str(output_file),
    pagesize=A4
)

content = []

# Read policy text
lines = input_file.read_text(encoding="utf-8").splitlines()

# Convert text lines into PDF paragraphs
for line in lines:
    line = line.strip()

    if not line:
        content.append(Spacer(1, 10))

    elif line == "COMPANY IT SUPPORT POLICY":
        content.append(Paragraph(escape(line), styles["Title"]))

    elif line.endswith(":"):
        content.append(Paragraph(escape(line), styles["Heading2"]))

    else:
        content.append(Paragraph(escape(line), styles["BodyText"]))

# Generate PDF
pdf.build(content)

print("PDF created successfully!")
print(f"Location: {output_file}")
