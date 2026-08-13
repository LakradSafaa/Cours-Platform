from courses.services.pdf_service import extract_text_from_pdf

pdf = r"D:\CoursPlatform\test.pdf"

text = extract_text_from_pdf(pdf)

print(text[:3000])