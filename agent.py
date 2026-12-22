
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


# INTERACTIVE DOCUMENT QUESTIONS


def answer_document_question(
    document_text,
    question,
    conversation_history
):

    # Instructions for the AI assistant
    instructions = """
You are an AI research assistant that answers questions
about uploaded documents.

Your responsibilities:

1. Use the supplied document as your primary source.
2. Answer questions using information from the document.
3. Remember previous questions and answers in the conversation.
4. Use previous conversation messages to understand follow-up questions.
5. Explain complex information using simple language.
6. Do not invent facts, statistics, names or findings.
7. Clearly distinguish facts from inferences.
8. If the document does not contain the requested information,
   clearly state that.
9. If a question is unrelated to the document, explain that
   your role is to answer questions about the uploaded document.

Always prioritize information in the document over assumptions
or unsupported statements.
"""

    # Build the conversation messages
    messages = [

        {
            "role": "system",
            "content": instructions
        }

    ]

    # Include previous conversation messages
    messages.extend(conversation_history)

    # Add the document and current question
    messages.append(
        {
            "role": "user",

            "content": f"""
DOCUMENT CONTENT:

{document_text}

CURRENT QUESTION:

{question}

Answer the question using the document and relevant
previous conversation context.
"""
        }
    )

    # Send the conversation to Ollama
    response = ollama.chat(

        model=MODEL,

        messages=messages,

        options={
            "temperature": 0.2,
            "num_ctx": 8192
        }
    )

    # Retrieve the AI response
    answer = response["message"]["content"]

    # Store the current question in conversation history
    conversation_history.append(
        {
            "role": "user",
            "content": question
        }
    )

    # Store the AI response in conversation history
    conversation_history.append(
        {
            "role": "assistant",
            "content": answer
        }
    )

    return answer


# INTERACTIVE QUESTION SESSION


def interactive_question_session(document_text):

    print("\n========== DOCUMENT QUESTION SESSION ==========")

    print("You can now ask questions about your document.")

    print("The AI will remember previous questions and answers.")

    print("Type 'exit' to end the conversation.")

    print("Type 'clear' to clear conversation history.")

    print("================================================")

    # Store previous questions and answers
    conversation_history = []

    while True:

        question = input("\nYou: ").strip()

        # Check whether the user wants to exit
        if question.lower() == "exit":

            print("\nEnding document question session.")

            break

        # Check whether the user entered an empty question
        if not question:

            print("\nPlease enter a question.")

            continue

        # Clear conversation history
        if question.lower() == "clear":

            conversation_history.clear()

            print("\nConversation history cleared.")

            continue

        try:

            print("\nAI is thinking...")
            print("Please wait...\n")

            answer = answer_document_question(
                document_text,
                question,
                conversation_history
            )

            print("\nAgent:")
            print(answer)

        except Exception as error:

            print("\nCould not answer the question.")

            print(f"Error: {error}")

            print(
                "Check whether Ollama is running "
                "and the model is installed."
            )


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
    print("3. Ask questions about document")
    print("4. Exit")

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

    elif choice == "3":

        # Start interactive document question session
        interactive_question_session(document_text)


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

        if choice in ["1", "2", "3"]:

            try:

                process_analysis(document_text, choice)

            except Exception as error:

                print(f"\nAnalysis failed: {error}")

                print(
                    "Check whether Ollama is running "
                    "and the model is installed."
                )

        elif choice == "4":

            print("\nThank you for using AI File Analysis Agent!")

            break

        else:

            print("\nInvalid option. Please choose 1, 2, 3 or 4.")


# PROGRAM ENTRY POINT


if __name__ == "__main__":

    main()
