import fitz  # PyMuPDF
import os

class DocumentLoader:
    def __init__(self, documents_dir):
        self.documents_dir = documents_dir
    
    def extract_text_from_pdf(self, pdf_path):
        """Extract text from PDF using PyMuPDF. Handle scanned PDFs gracefully."""
        try:
            doc = fitz.open(pdf_path)
            text_by_page = []
            for page_num, page in enumerate(doc):
                text = page.get_text()
                if text.strip():
                    text_by_page.append({
                        'page': page_num + 1,
                        'text': text
                    })
            doc.close()
            
            if not text_by_page:
                raise ValueError("No extractable text found. This may be a scanned PDF requiring OCR.")
            
            return text_by_page
        except Exception as e:
            if "No extractable text" in str(e):
                raise e
            raise Exception(f"Error extracting PDF: {str(e)}")
    
    def load_all_pdfs(self):
        """Load all PDFs from documents directory"""
        documents = []
        if not os.path.exists(self.documents_dir):
            return documents
        
        for filename in os.listdir(self.documents_dir):
            if filename.lower().endswith('.pdf'):
                pdf_path = os.path.join(self.documents_dir, filename)
                try:
                    pages = self.extract_text_from_pdf(pdf_path)
                    for page_info in pages:
                        documents.append({
                            'filename': filename,
                            'page': page_info['page'],
                            'text': page_info['text']
                        })
                except Exception as e:
                    print(f"Warning: Could not load {filename}: {e}")
        return documents
