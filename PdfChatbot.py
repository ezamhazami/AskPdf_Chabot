import os 
from IPython.display import Markdown,display
from dotenv import load_dotenv
import google.generativeai as genai
from PyPDF2 import PdfReader
from langchain_classic.memory import ConversationBufferMemory


#get key
load_dotenv()
google_api_key=os.getenv("GOOGLE_API_KEY")

#configure client
genai.configure(api_key=google_api_key)
gemini_model=genai.GenerativeModel("gemini-2.5-flash")
print(f"gemini api {google_api_key[:5]}")

def print_markdown(text):
    display(Markdown(text))


# Conversation memory
memory = ConversationBufferMemory(memory_key="chat_history")

def askPdf(pdf_path,question):
    text=""
    
    #read pdf
    pdf_reader=PdfReader(pdf_path)
    for page in pdf_reader.pages:
        content = page.extract_text()
        if content:
            text += content
        
    # 3. Retrieve conversation history from memory
    history = memory.load_memory_variables({})["chat_history"]

    # Components
    persona = "You are an expert academic tutor with vast knowledge across all fields.\n"

    # Updated instruction to handle the 'not found' logic
    instruction = (
        f"Analyze the provided PDF text: {text}.\n"
        "1. Use the 'Conversation history' to understand context and follow-up questions.\n"
        "2. If the specific answer is in the PDF, cite it.\n"
        "3. If the answer is NOT in the PDF AND cannot be inferred from the Conversation history, "
        "explicitly state 'From the text: Not found' and then stop dont give your explaination .\n"
    )
    
    context = "Ensure the student understands the concept through clear definitions and relatable examples.\n"

    # Re-structured to follow your "From the text" vs "My explanation" layout
    data_format = (
        "Structure your response exactly as follows:\n"
        "1. **From the text :** [Provide the direct answer/quote from the PDF here. If not found, write 'Not found in the PDF.']\n"
        "2. **My explanation :** [Provide a detailed academic explanation with examples to help the student learn.]\n"
        "3. **Key Takeaways :** [A short bullet-point summary of 2-3 main points.]\n"
        "Keep the 'My explanation' section between 3–5 sentences.\n"
    )

    audience = "The answer is intended for students.\n"
    tone = "The tone should be professional, encouraging, and clear.\n"
    question_component = f"Question to answer: {question}\n"

    # Combine into a single template
    template = (
        persona + instruction + context + data_format + audience + tone + question_component + 
        f"Conversation history:\n{history}\n<|assistant|>"
    )

    response=gemini_model.generate_content(template)

    # 6. SAVE the interaction to memory for the next turn
    memory.save_context({"input": question}, {"output": response.text})
    return response.text
    



