from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
import os 
import time 

print("Step 1 : Loading Environment Variables ...")


load_dotenv(override = True )

api_key = os.getenv("GOOGLE_API_KEY")
print("Step 2 : Environment Variables Loaded Successfully.",bool(api_key))

print("step3 : Initializing Gemini ...")

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0.3,
    timeout=60,
    max_retries = 2
)

print("step4: sending request to Gemini ...")

start_time = time.time()
try:
    response = llm.invoke("Explain what an AI  support agent does in two sentence ")
   
    end_time = time.time()
    print("step5: response received from Gemini ...")
    print(response.content)
    print("Time taken for Responce :", end_time - start_time,"seconds")
except Exception as error:
    print("\n Gemini request failed.")
    print("Error:",error)    