
from pathlib import Path

import ollama
import pandas as pd

from pypdf import PdfReader
from docx import Document

# CONFIGURATION

MODEL = "llama3.2:3b"

SUPPORTED_FORMATS = {
    ".pdf",
    ".txt",
    ".docx",
    ".csv"
}

MAX_FILE_SIZE_MB = 50


# PDF EXTRACTION


def extract_pdf_text(file_path):

    reader = PdfReader(str(file_path))

    document_text = ""

    for page_number, page in enumerate(reader.pages, start=1):

        page_text = page.extract_text()

        if page_text:

            document_text += f"\n--- Page {page_number} ---\n"
            document_text += page_text

    return document_text

# TXT EXTRACTION

def extract_txt_text(file_path):

    # Read text using UTF-8 encoding
    try:

        return file_path.read_text(encoding="utf-8")

    except UnicodeDecodeError:

        # Try another common encoding
        return file_path.read_text(encoding="latin-1")


# DOCX EXTRACTION


def extract_docx_text(file_path):

    document = Document(str(file_path))

    document_text = ""

    # Extract paragraphs
    for paragraph in document.paragraphs:

        if paragraph.text.strip():

            document_text += paragraph.text + "\n"

    # Extract tables
    for table_number, table in enumerate(document.tables, start=1):

        document_text += f"\n--- Table {table_number} ---\n"

        for row in table.rows:

            row_text = " | ".join(
                cell.text.strip() for cell in row.cells
            )

            document_text += row_text + "\n"

    return document_text


# CSV EXTRACTION


def extract_csv_text(file_path):

    dataframe = pd.read_csv(file_path)

    # Convert CSV data into readable text
    return dataframe.to_string(index=False)



# GENERAL DOCUMENT EXTRACTION

def extract_document_text(file_path):

    extension = file_path.suffix.lower()

    if extension == ".pdf":

        return extract_pdf_text(file_path)

    elif extension == ".txt":

        return extract_txt_text(file_path)

    elif extension == ".docx":

        return extract_docx_text(file_path)

    elif extension == ".csv":

        return extract_csv_text(file_path)

    else:

        raise ValueError("Unsupported file format.")


# AI DOCUMENT SUMMARIZATION


def summarize_document(document_text):

    response = ollama.chat(

        model=MODEL,

        messages=[
            {
                "role": "system",

                "content": (
                    "You are an AI document summarization assistant. "
                    "Read documents carefully and produce accurate summaries. "
                    "Only use information found in the supplied document. "
                    "Do not invent facts or findings. "
                    "If information is missing, state that clearly."
                )
            },

            {
                "role": "user",

                "content": f"""
Summarize the following document.

DOCUMENT:
{document_text}

Organize the summary using these sections:

1. DOCUMENT OVERVIEW
Explain the main topic and purpose.

2. MAIN IDEAS
Identify and explain the important ideas.

3. IMPORTANT FINDINGS
Highlight important findings and observations.

4. CONCLUSION
Explain the overall message of the document.

Use clear language and avoid unnecessary repetition.
"""
            }
        ],

        options={
            "temperature": 0.3,
            "num_ctx": 8192
        }
    )

    return response["message"]["content"]


# KEY INFORMATION EXTRACTION


def extract_key_information(document_text):

    response = ollama.chat(

        model=MODEL,

        messages=[
            {
                "role": "system",

                "content": (
                    "You are an AI information extraction assistant. "
                    "Extract accurate information from documents. "
                    "Only include information supported by the document. "
                    "Do not invent names, dates, statistics or facts. "
                    "If information is unavailable, state 'Not specified'."
                )
            },

            {
                "role": "user",

                "content": f"""
Extract important information from this document.

DOCUMENT:
{document_text}

Organize the extracted information using these sections:

1. DOCUMENT TITLE
2. MAIN TOPIC
3. RESEARCH PURPOSE
4. KEY POINTS
5. IMPORTANT KEYWORDS
6. NAMES AND ORGANIZATIONS
7. IMPORTANT DATES AND STATISTICS
8. MAIN CONCLUSION
9. RECOMMENDATIONS

Only include information supported by the document.

If information is unavailable, write "Not specified".

Present the information clearly.
"""
            }
        ],

        options={
            "temperature": 0.2,
            "num_ctx": 8192
        }
    )

    return response["message"]["content"]


# FILE VALIDATION

def validate_file(file_path):

    # Check whether the file exists
    if not file_path.is_file():

        raise FileNotFoundError("File not found.")

    # Check supported file formats
    if file_path.suffix.lower() not in SUPPORTED_FORMATS:

        raise ValueError(
            "Unsupported file format. "
            "Supported formats: PDF, TXT, DOCX and CSV."
        )

    # Check whether the file is empty
    if file_path.stat().st_size == 0:

        raise ValueError("The selected file is empty.")

    # Check maximum file size
    file_size_mb = file_path.stat().st_size / (1024 * 1024)

    if file_size_mb > MAX_FILE_SIZE_MB:

        raise ValueError(
            f"File exceeds the maximum size of {MAX_FILE_SIZE_MB} MB."
        )


# DISPLAY ANALYSIS MENU


def display_menu():

    print("\n========== ANALYSIS OPTIONS ==========")

    print("1. Summarize document")
    print("2. Extract key information")
    print("3. Exit")

    print("======================================")



# PROCESS DOCUMENT ANALYSIS


def process_analysis(document_text, choice):

    if choice == "1":

        print("\nGenerating document summary...")
        print("Using local AI. Please wait...\n")

        result = summarize_document(document_text)

        print("\n========== DOCUMENT SUMMARY ==========\n")

        print(result)

        print("\n======================================")

    elif choice == "2":

        print("\nExtracting key information...")
        print("Using local AI. Please wait...\n")

        result = extract_key_information(document_text)

        print("\n========== EXTRACTED INFORMATION ==========\n")

        print(result)

        print("\n===========================================")


# MAIN PROGRAM


def main():

    print("\n===================================")
    print("       AI FILE ANALYSIS AGENT")
    print("       Powered by Llama 3.2")
    print("===================================\n")

    # GET DOCUMENT PATH

    file_path = input(
        "Enter the path to your document: "
    ).strip()

    file_path = Path(
        file_path.strip('"')
    ).expanduser()

    # VALIDATE DOCUMENT

    try:

        validate_file(file_path)

    except (FileNotFoundError, ValueError) as error:

        print(f"\nError: {error}")
        return

    # EXTRACT DOCUMENT TEXT

    print("\nExtracting document text...")

    try:

        document_text = extract_document_text(file_path)

    except Exception as error:

        print(f"\nCould not read document: {error}")
        return

    # CHECK EXTRACTED CONTENT

    if not document_text.strip():

        print("\nNo readable text was found in this document.")
        print("The document may be empty or image-based.")
        return

    # DISPLAY DOCUMENT INFORMATION

    print("\nDocument extracted successfully!")

    print(f"File name: {file_path.name}")

    print(f"File format: {file_path.suffix.upper()}")

    print(f"Characters extracted: {len(document_text)}")

    # ANALYSIS LOOP

    while True:

        display_menu()

        choice = input("\nChoose an option: ").strip()

        if choice == "1" or choice == "2":

            try:

                process_analysis(document_text, choice)

            except Exception as error:

                print(f"\nAnalysis failed: {error}")

                print(
                    "Check whether Ollama is running "
                    "and the model is installed."
                )

        elif choice == "3":

            print("\nThank you for using AI File Analysis Agent!")

            break

        else:

            print("\nInvalid option. Please choose 1, 2 or 3.")


# PROGRAM ENTRY POINT


if __name__ == "__main__":

    main()
