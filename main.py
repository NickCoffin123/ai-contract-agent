import os

from tools import get_contract, calculate_notice_deadline, convert_currency
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("API key not provided")

client = genai.Client(api_key=api_key)
config = types.GenerateContentConfig(
    tools=[get_contract, calculate_notice_deadline, convert_currency],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(
        disable=True
    )
)

history = []
tool_registry = {
    "get_contract":get_contract,
    "calculate_notice_deadline":calculate_notice_deadline,
    "convert_currency":convert_currency
                 }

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

    count = 0

    while True:
        if count >= 5:
            print("Unable to return answer in allotted number of attempts.")
            break
        count += 1
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=history,
            config=config
        )

        function_calls = response.function_calls

        if function_calls:
            history.append(response.candidates[0].content)

            function_responses = []

            for function_call in function_calls:

                function_call_name = function_call.name

                if function_call_name:
                    tool = tool_registry.get(function_call_name)

                    if tool:
                        arguments = function_call.args or {}
                        try:
                            result = tool(**arguments)
                        except Exception as error:
                            result = {
                                "success": False,
                                "error": str(error)
                            }
                    else:
                        result = {
                            "success": False,
                            "error": "Tool not found."
                        }
                    function_response = types.Part.from_function_response(
                        name=function_call_name,
                        response={"result": result}
                    )
                    function_response.function_response.id = function_call.id
                    function_responses.append(function_response)
            history.append(
                types.Content(
                    role="user",
                    parts=function_responses
                ))

        else:
            history.append(response.candidates[0].content)
            print(response.text)
            break