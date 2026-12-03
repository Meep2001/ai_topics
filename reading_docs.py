from pypdf import PdfReader
from docx import Document

# Reading text
def read_file(filePath):
    with open(filePath, "r", encoding="utf-8") as file:
        text= file.read()
    return text

text = read_file('student_handbook.txt')
# print(text)

# Reading PDF
def read_pdf(filepath):
    reader = PdfReader(filepath)
    pages = []
    for page_number, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        pages.append({
            "page": page_number+1,
            "text": text
        })
    return pages

# print(read_pdf('ielts_common_idioms.pdf'))

def read_docx(file_path):
    document = Document(file_path)
    paragraphs = []
    for para in document.paragraphs:
        if(para.text.strip()):
            paragraphs.append(para.text)
    return "\n".join(paragraphs)

print(read_docx('Docx.docx'))
        