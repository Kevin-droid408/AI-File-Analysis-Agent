import os
from openai import OpenAI

# Now we create an OpenAI client
client = OpenAI()

file_path = input("Enter the path to your file: ")

# checking if the file exists
if not os.path.exists(file_path):
    print("File not found.")
    exit()

# sending the file to the API
with open(file_path, "rb") as file:             # r = read and b = binary
    uploaded_file = client.files.create(
        file=file,
        purpose="user_data"
    )

print("Uploaded file: ", uploaded_file.id)

instructions = """
You are a file analysis assistant.
Your job is to carefully analyze the file provided by the user.
Answer questions using information from the file.
If the answer cannot be found in the file, clearly say that the information is not available in the file.
Do not invent facts.
When useful, organize your answer with headings and bullet points.
"""

question = input("What would you like me to analyze? ")

# sending the file and question to the model
response =  client.responses.create(
    model="gpt-5",
    instructions=instructions,
    input=[
        {
            "role": "user",
            "content": [
                {
                    "type": "input_text",
                    "text": question
                },
                {
                    "type": "input_file",
                    "file_id": uploaded_file.id
                }
            ]
        }
    ]
)

print("\nAgent:\n")
print(response.output_text)

