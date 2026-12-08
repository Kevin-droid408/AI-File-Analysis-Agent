
# AI File Analysis Agent

An AI-powered document analysis application built with Python and locally running Llama 3.2 through Ollama.

The application allows users to upload and analyze documents, generate summaries, and extract important information without relying on cloud-based AI APIs.

## Project Overview

The AI File Analysis Agent is designed to simplify document analysis by using a locally installed Large Language Model (LLM).

Users can provide documents in different formats, and the system extracts their text before processing it using Llama 3.2.

The application currently supports document summarization and key information extraction.

## Features

### Implemented Features

- Local AI processing using Ollama.
- Llama 3.2 (3B) language model integration.
- PDF text extraction.
- TXT file extraction.
- DOCX file extraction.
- CSV file extraction.
- AI-powered document summarization.
- Key information extraction.
- File format validation.
- File size validation.
- Interactive command-line menu.
- Error handling for unsupported and invalid files.

### Planned Features

- Interactive document questions.
- Document comparison.
- Graphical user interface (GUI).
- Improved handling of large documents.
- Export analysis results to files.
- OCR support for scanned PDF documents.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Ollama | Runs the local AI model |
| Llama 3.2 (3B) | Document analysis and processing |
| pypdf | PDF text extraction |
| python-docx | Word document extraction |
| pandas | CSV file processing |
| pathlib | File and directory management |

## Supported File Formats

The application currently supports the following formats:

| Format | Extension | Extraction Method |
|---|---|---|
| PDF | .pdf | pypdf |
| Text | .txt | Python pathlib |
| Word | .docx | python-docx |
| CSV | .csv | pandas |

Maximum supported file size: 50 MB.

Note: Large documents may exceed the language model's context limit.

## Project Structure

```text
AI-File-Analysis-Agent/
│
├── .venv/
├── agent.py
├── requirements.txt
├── README.md
├── LICENSE
└── research.pdf
```

## System Requirements

Before running the application, ensure that you have:

- Windows, Linux or macOS.
- Python 3.10 or later.
- Ollama installed.
- Llama 3.2 (3B) downloaded.
- At least 8 GB RAM recommended.
- Sufficient disk space for the AI model and dependencies.

## Installation and Setup

### 1. Clone the Repository

Clone the project from GitHub:

```bash
git clone https://github.com/Kevin-droid408/AI-File-Analysis-Agent.git
```

Navigate into the project directory:

```bash
cd AI-File-Analysis-Agent
```

### 2. Create a Virtual Environment

Create a Python virtual environment:

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

Then activate the environment again:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

Install the required Python packages:

```bash
python -m pip install -r requirements.txt
```

### 5. Install Ollama

Download and install Ollama:

https://ollama.com/download

Verify the installation:

```bash
ollama --version
```

### 6. Download Llama 3.2

Download the local AI model:

```bash
ollama pull llama3.2:3b
```

Verify that the model is installed:

```bash
ollama list
```

### 7. Run the Application

Start the application:

```bash
python agent.py
```

## Usage

### Step 1: Start the Application

Run:

```bash
python agent.py
```

### Step 2: Provide a Document

Enter the path to the document you want to analyze.

Example:

```text
Enter the path to your document: research.pdf
```

The application extracts the document's text.

### Step 3: Select an Analysis Option

The application displays the following menu:

```text
========== ANALYSIS OPTIONS ==========

1. Summarize document
2. Extract key information
3. Exit

======================================

Choose an option:
```

### Option 1: Summarize Document

Generates a summary containing:

1. Document overview.
2. Main ideas.
3. Important findings.
4. Conclusion.

### Option 2: Extract Key Information

Extracts:

1. Document title.
2. Main topic.
3. Research purpose.
4. Key points.
5. Important keywords.
6. Names and organizations.
7. Important dates and statistics.
8. Main conclusion.
9. Recommendations.

### Option 3: Exit

Closes the application.

## Example

Suppose the user provides a research document titled:

**The Impact of Artificial Intelligence on Education**

The agent can identify information such as:

| Category | Example |
|---|---|
| Main topic | Impact of AI on education |
| Research purpose | Examine the benefits and challenges of AI in education |
| Key points | Personalized learning, tutoring and automated grading |
| Challenges | Privacy, overdependence and unequal access |
| Conclusion | AI should complement educators rather than replace them |

These are illustrative examples, not guaranteed model outputs.

## Configuration

The AI model and file size limit can be configured in `agent.py`.

```python
# CONFIGURATION

MODEL = "llama3.2:3b"

SUPPORTED_FORMATS = {
    ".pdf",
    ".txt",
    ".docx",
    ".csv"
}

MAX_FILE_SIZE_MB = 50
```

To use another locally installed Ollama model, change the `MODEL` variable to its installed model name.

## Dependencies

The project uses the following Python packages:

```text
ollama
pandas
pypdf
python-docx
```

To generate the dependency file:

```bash
python -m pip freeze > requirements.txt
```

## Privacy and Security

This project uses locally running AI through Ollama.

- Document processing is performed locally.
- No OpenAI API key is required.
- No OpenAI API credits are required.
- Document text is sent to the local Ollama service for analysis.
- Documents are not intentionally uploaded to a cloud AI service by this application.

Users should still protect sensitive documents and their local computer.

## Current Limitations

- Scanned PDFs require OCR, which is not yet implemented.
- Large documents may exceed the model's context window.
- CSV files are converted into text before AI analysis.
- The application currently uses a command-line interface.
- AI-generated results may contain inaccuracies and should be verified.

## Development Roadmap

| Feature | Status |
|---|---|
| Local AI installation | Complete |
| PDF text extraction | Complete |
| AI document summarization | Implemented |
| Key information extraction | Implemented |
| Multiple file formats | Implemented |
| Interactive document questions | Planned |
| Document comparison | Planned |
| Graphical user interface | Planned |

## Future Improvements

Future versions aim to introduce:

- Question answering based on document contents.
- Comparison of two or more documents.
- Graphical user interface.
- Exporting summaries and extracted information.
- Better processing of large documents.
- OCR for image-based documents.
- Improved analysis accuracy.

## Author

Developed as a Python-based AI document analysis project.


## License

This project is licensed under the MIT License.

You are free to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of this software, subject to the conditions of the MIT License.

