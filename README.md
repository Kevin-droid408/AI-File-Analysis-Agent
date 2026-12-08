
# AI Research Assistant

An AI-powered research assistant built with Python and the OpenAI API. The application allows users to upload documents and interact with an AI assistant to summarize, explain, analyze, and answer questions about their files.

The project is designed to help students understand academic papers, analyze tabular data, and extract useful information from general documents.

## Features

- **Document Upload:** Upload documents directly to the OpenAI API.
- **Multiple File Formats:** Supports PDF, TXT, DOCX, and CSV files.
- **Summarization:** Generate summaries of important information.
- **Explanation:** Explain complex document content in beginner-friendly language.
- **Document Analysis:** Perform detailed analysis of uploaded files.
- **Interactive Questions:** Ask questions about uploaded documents and receive answers based on their contents.
- **Research Assistance:** Identify research questions, methodologies, results, conclusions, and limitations.
- **Data Analysis:** Identify columns, patterns, trends, and unusual values in tabular data.
- **Source-Based Responses:** Instructs the AI to use the uploaded document as its primary source and avoid inventing information.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| OpenAI API | AI-powered document analysis |
| OpenAI Python SDK | Communication with the OpenAI API |

## Supported File Formats

| Format | Extension |
|---|---|
| PDF | `.pdf` |
| Text | `.txt` |
| Microsoft Word | `.docx` |
| CSV | `.csv` |

## Project Structure

```text
AI-Research-Assistant/
│
├── .venv/
├── agent.py
├── requirements.txt
├── README.md
├── .gitignore
└── LICENSE
```

## Requirements

Before running the project, make sure you have:

- Python 3.10 or later
- An OpenAI API account
- An OpenAI API key
- Internet connection
- Required Python packages

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Kevin-droid408/AI-File-Analysis-Agent.git
```

Navigate into the project directory:

```bash
cd AI-Research-Assistant
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install openai
```

Alternatively, install the dependencies from `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 5. Configure your OpenAI API key

Create an API key from the OpenAI Platform:

https://platform.openai.com/api-keys

Set your API key as an environment variable.

**Windows PowerShell:**

```powershell
$env:OPENAI_API_KEY="your-api-key"
```

Replace `your-api-key` with your actual API key.

The application uses the OpenAI Python SDK, which reads the API key from the environment automatically.

**Important:** Never upload your API key to GitHub or include it directly in your source code.

## Running the Application

Run the following command:

```powershell
python agent.py
```

Enter the path to the document you want to analyze when prompted.

Example:

```text
Enter the path to your file: research.pdf
```

## How to Use

After successfully uploading your document, the application provides four analysis modes.

### 1. Summarize

Generates a summary containing the most important information from the uploaded document.

### 2. Explain

Explains the document's content using simple, beginner-friendly language.

### 3. Analyze

Performs a detailed analysis based on the type of document.

For research papers, the assistant identifies:
- Research questions
- Methodology
- Results
- Conclusions
- Limitations

For tabular data, it identifies:
- Columns
- Important patterns
- Unusual values
- Trends

### 4. Question

Allows users to ask questions about the uploaded document interactively.

Users can ask multiple questions without uploading the document again during the same session.

To end the conversation, type:

```text
exit
```

## AI Instructions

The assistant is configured to:

- Use the uploaded file as its primary source.
- Avoid inventing facts or numerical results.
- Distinguish facts from inferences.
- Identify when the document does not contain enough information.
- Explain information in clear and simple language.

## Configuration

The application currently uses:

```python
model="gpt-5"
```

This specifies the OpenAI model used to generate responses.

The model must be available to your API account.

## Security and Privacy

This project sends uploaded documents to the OpenAI API for processing.

Do not upload confidential, sensitive, or private documents unless you have permission and understand the applicable data-handling policies.

Keep your API key secure and never commit it to the repository.

## Limitations

- Requires an internet connection.
- Requires a valid OpenAI API key.
- API usage may incur costs depending on your account and usage.
- File uploads and processing are subject to OpenAI API limits and supported file types.
- The application currently operates through a command-line interface.
- Uploaded files are not automatically deleted by this application.

## Future Improvements

Potential future improvements include:

- Graphical user interface (GUI).
- Document comparison.
- Saving analysis results.
- Exporting summaries and reports.
- More advanced data analysis.
- Improved error handling.
- Support for additional document formats.
- Document history and session management.

## License

This project is licensed under the MIT License.

You are free to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of this software, subject to the conditions of the MIT License.

See the [LICENSE](LICENSE) file for the full license text.

## Author

Developed as a Python and AI project to explore document processing, artificial intelligence, and interactive research assistance.
