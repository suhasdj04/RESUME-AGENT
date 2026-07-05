# # test_setup.py 
# import streamlit 
# import langchain 
# import langgraph 
# import anthropic 
# import pdfplumber 
# import docx 
# import firecrawl 
# from dotenv import load_dotenv 
# import os 
# load_dotenv() 
# # Test Anthropic API 
# client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY")) 
# msg = client.messages.create( 
# model="claude-sonnet-4-6", 
# max_tokens=50, 
# messages=[{"role": "user", "content": "Say: Setup successful!"}] 
# ) 
# print("All imports working!")  
# print("Anthropic API:", msg.content[0].text) 


# import streamlit
# import langchain
# import langgraph
# import anthropic
# import pdfplumber
# import docx
# import firecrawl
# from google import genai
# from groq import Groq
# from dotenv import load_dotenv
# import os

# load_dotenv()

# # client = anthropic.Anthropic(
# #     api_key=os.getenv("GEMINI_API_KEY")
# # )

# client = genai.Client(
#      api_key=os.getenv("GEMINI_API_KEY")
#  )

# # msg = client.models.generate_content(
# #     # model="claude-sonnet-4-6",
# #     model = "gemini-2.5-flash",
# #     # max_tokens=50,
# #     messages=[
# #         {
# #             "role": "user",
# #             "content": "Say: Setup successful!"
# #         }
# #     ]
# # )

# msg = client.interactions.create(
#     model="gemini-3.5-flash",
#     input="Explain how AI works in a few words"
# )
# print(msg.output_text)

# print("✅ All imports working!")
# # print(msg.content[0].text)
# # print(response.text)


# test_setup.py
import sys

# Check Python version
print(f"Python: {sys.version_info.major}.{sys.version_info.minor}")

# Check all packages are installed
packages = [
    "streamlit",
    "langchain",
    "langgraph",
    "pdfplumber",
    "docx",
    "httpx",
    "bs4",
    "dotenv",
    "groq"
]

for pkg in packages:
    try:
        __import__(pkg)
        print(f"  ✅ {pkg}")
    except ImportError:
        print(f"  ❌ {pkg} — run: pip install {pkg}")

# Check API key exists and works
import os
from dotenv import load_dotenv

load_dotenv()  # reads your .env file

key = os.getenv("GROQ_API_KEY")

if not key:
    print("\n❌ GROQ_API_KEY missing from .env file")
else:
    print("\n🔑 API key found — testing Groq connection...")
    from groq import Groq

    client = Groq(api_key=key)
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",  # fast and free model
        messages=[{"role": "user", "content": "Say exactly: Setup successful!"}]
    )
    print(f"✅ Groq API: {response.choices[0].message.content.strip()}")