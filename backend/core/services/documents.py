import os
from pypdf import PdfReader
from docx import Document
from pathlib import Path
from django.conf import settings
from core.llm.gemini import extract_image_text

def extract_text(path, filename=''):
    ext=Path(filename or path).suffix.lower()
    if ext=='.pdf':
        try:
            import pypdfium2 as pdfium
            pdf_source=path.read() if hasattr(path,'read') else path
            if hasattr(path,'seek'): path.seek(0)
            document=pdfium.PdfDocument(pdf_source)
            try: return '\n'.join((page.get_textpage().get_text_range() or '') for page in document)
            finally: document.close()
        except Exception:
            if hasattr(path,'seek'): path.seek(0)
            reader=PdfReader(path); return '\n'.join(page.extract_text() or '' for page in reader.pages)
    if ext=='.docx':
        doc=Document(path); return '\n'.join(p.text for p in doc.paragraphs)
    if ext in ('.png','.jpg','.jpeg','.webp'):
        image_bytes=path.read() if hasattr(path,'read') else Path(path).read_bytes()
       
        return extract_image_text(image_bytes,api_key=settings.GEMINI_API_KEY,model=os.getenv('GEMINI_VISION_MODEL','gemini-3.8-flash'),mime_type={'.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp'}[ext])
    if ext in ('.txt','.md','.csv'):
        if hasattr(path,'read'):
            data=path.read()
            return data.decode('utf-8',errors='ignore') if isinstance(data,bytes) else data
        with open(path,'r',encoding='utf-8',errors='ignore') as f: return f.read()
    
    return ''

def chunks(text,size=None,overlap=None):
    size=int(size or os.getenv('CHUNK_SIZE','1200'))
    overlap=int(overlap if overlap is not None else os.getenv('CHUNK_OVERLAP','180'))
    if size <= 0 or overlap < 0 or overlap >= size: raise ValueError('CHUNK_SIZE must be positive and CHUNK_OVERLAP must be smaller than CHUNK_SIZE.')
    text=' '.join(text.split()); out=[]; start=0
    while start<len(text):
        out.append(text[start:start+size]); start+=size-overlap
    return out
