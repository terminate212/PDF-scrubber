import re
import csv
from pypdf import PdfReader
from pathlib import Path

def extract_fields(lines):
    return [lines[5], find_contact(lines), find_company_id(lines), find_delivery(lines), sanatize_subtotal(lines[1])]

def find_company_id(lines):
    for i, line in enumerate(lines):
        match = re.search(r"Supplier No:", line)
        if match:
            return lines[i+1]
        else:
            continue

def find_contact(lines):
    line_text = "".join(lines)

    match = re.search(r"Contact : [^,]+[,][^,]+[,]", line_text)
    if match:
        extract_match = re.search(r":.+", match.group(0)) 
        if extract_match:
            return extract_match.group(0)[2:]
        else:
            exit("couldnt find email and name but found contact")
    else:
        exit("couldnt find contact")

def find_delivery(lines):
    line_text = "".join(lines)

    match = re.search(r"Ship To Code[^0-9]+[0-9]+", line_text)
    if match:
        extract_match = re.search(r"[0-9]+", match.group(0)) 
        if extract_match:
            return extract_match.group(0)
        else:
            exit("couldnt find delivery code but found delivery")
    else:
        pass
        exit("couldnt find delivery")

def sanatize_subtotal(line):
    match = re.search(r"£ [^ ]+", line)
    if match:
        return match.group(0)
    else:
        exit("couldnt sanatize subtotal")

def get_pdf_paths():
    data_folder = Path(__file__).parent / "data"
    return [str(p) for p in data_folder.glob("*.pdf")]

def extract_data_from_pdfs():
    field_names = ["Order Number", "Contact Info", "Company ID", "Ship Code", "SubTotal"]
    total_pdf_data = []

    for pdf_path in get_pdf_paths():
        pdf_data = {}

        reader = PdfReader(pdf_path)

        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"

        lines = text.split('\n')
        print(extract_fields(lines))

        for i, field in enumerate(extract_fields(lines)):
            pdf_data[field_names[i]] = field

        total_pdf_data.append(pdf_data)
    return total_pdf_data        

def upload_to_csv(data):
    with open('output.csv', 'a', newline='') as file:
        fieldnames = ["Order Number", "Contact Info", "Company ID", "Ship Code", "SubTotal"]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        
        #writer.writeheader()
        writer.writerows(data)

def main():
    data = extract_data_from_pdfs()
    upload_to_csv(data)
        
if __name__ == "__main__":
    main()
