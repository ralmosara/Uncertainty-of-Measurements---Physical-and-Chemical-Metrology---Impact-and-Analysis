import os
from pypdf import PdfReader

def extract_text_from_pdfs():
    files = sorted([f for f in os.listdir('.') if f.endswith('.pdf')])
    
    for filename in files:
        print(f"\n--- Processing {filename} ---\n")
        try:
            reader = PdfReader(filename)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            
            # Print first 2000 chars of each file to avoid huge output, or capture key sections
            print(text[:2000]) 
            print("...[truncated]...")
        except Exception as e:
            print(f"Error reading {filename}: {e}")

if __name__ == "__main__":
    extract_text_from_pdfs()
