from pathlib import Path
from pypdf import PdfReader

def extract_text_from_pdf(pdf_path: str) -> str:
    
    
    #reads pdf file
    
    path  = Path(pdf_path)
    
    if not path.exists() or not path.is_file():
      raise FileNotFoundError(f"File not found: {pdf_path}")
    
    render = PdfReader(str(path))
    text_parts = []
    
    for page in render.pages:
        page_text = page.extract_text() or ""
        text_parts.append(page_text)
    
    full_text = "\n".join(text_parts).strip()
    
    if not full_text:
      #when the file corrupted or empty or unreadable
      raise ValueError(f"No extractable text found in the PDF: {pdf_path}")
    
    return full_text
      
        
