import os

from tools import get_contract
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("API key not provided")

client = genai.Client(api_key=api_key)
config = types.GenerateContentConfig(
    tools=[get_contract],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(
        disable=True
    )
)

history = []

while True :
    question = input("What would you like to ask? Type quit to exit: ").strip()
    if question.lower() == "quit":
        break
    if not question:
        continue

    history.append({
        "role":"user",
        "parts": [{"text": question}]
    })

    while True:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=history,
            config=config
        )

        if response.function_calls:

            history.append(response.candidates[0].content)

            for function_call in response.function_calls:
                if function_call.name == "get_contract":
                    company_name = function_call.args["company_name"]
                    result = get_contract(company_name)
                    function_response = types.Part.from_function_response(
                        name=function_call.name,
                        response={"result": result}
                    )
                    function_response.function_response.id = function_call.id
                    history.append(
                        types.Content(
                            role="user",
                            parts=[function_response]
                        ))
        else:
            history.append(response.candidates[0].content)
            print(response.text)
            break