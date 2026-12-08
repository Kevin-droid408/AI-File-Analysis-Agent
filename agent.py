import os
from openai import OpenAI

# Now we create an OpenAI client
client = OpenAI()

file_path = input("Enter the path to your file: ").strip()

# checking if the file exists
if not os.path.exists(file_path):
    print("File not found.")
    exit()

# Allowed file types.
allowed_extensions = {
    ".pdf",
    ".txt",
    ".docx",
    ".csv"   
}

# Get the file extension
extension = os.path.splitext(file_path)[1].lower()

if extension not in allowed_extensions:
    print(f"Unsupported file type: {extension}")
    print("Supported types:", ", ".join(allowed_extensions))
    exit()


# sending the file to the API
try:
    with open(file_path, "rb") as file:             # r = read and b = binary
        uploaded_file = client.files.create(
            file=file,
            purpose="user_data"
        )

except Exception as error:
    print("The file could not be uploaded.")
    print(error)
    exit()

print(f"\nSuccessfully uploaded: {os.path.basename(file_path)}")

# Agent's behavior
instructions = """
You are an AI research assistant specializing in helping students understand academic papers

First understand what type of information the uploaded file contains.

If the file is a research paper:
- Identify the research question.
- Explain the methodology.
- Summarize the results.
- Explain the conclusion.
- Identify limitations.

If the file contains tabular data:
- Identify the columns.
- Describe important patterns.
- Identify unusual values when possible.
- Explain trends clearly.
- Do not invent numerical results.

If the file is a general document:
- Identify its main purpose.
- Summarize the important sections.
- Answer questions using information from the document.

Always:
- Use the file as your primary source.
- Do not invent facts.
- Clearly distinguish facts from inferences.
- Say when the file does not contain enough information.
- Use simple language.
"""

#Start the conversation.
print("\nYour file is ready to analyze.")

print("\nChoose an analysis mode:")
print("1. Summarize")
print("2. Explain")
print("3. Analyze")
print("4. Question")

mode = input("\nEnter your choice: ").strip().lower()

#  Set the task based on the selected mode
if mode in ["1", "summarize"]:
    task = "Summarize the most important information from the file."

elif mode in ["2", "explain"]:
    task = "Explain the file in beginner-friendly language."

elif mode in ["3", "analyze"]:
    task = "Perform a detailed analysis of the file."

elif mode in ["4", "question"]:
    task = "Answer the user's questions using the uploaded file."

else:
    print("Invalid mode selected.")
    exit()


# Start the conversation
print("\nYour AI research assistant is ready.")
print("Ask questions about the file.")
print("Type 'exit' when you are finished.")


while True:

    question = input("\nYou: ").strip()



    if question.lower() == "exit":
        print("Goodbye!")
        break

    if not question:
        print("Please enter a question.")
        continue

    try:
        response = client.responses.create(
            model="gpt-5",
            instructions=instructions,
            input=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": task + "\n\n User's question" + question
                        },
                        {
                            "type": "input_file",
                            "file_id": uploaded_file.id
                        }
                    ]
                }
            ]
        )

        # display the AI's response.
        print("\nAgent:")
        print(response.output_text)


    except Exception as error:
        print("\nThe agent encounterd an errpr.")
        print(error)