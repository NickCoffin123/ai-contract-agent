import os

from tools import get_contract, calculate_notice_deadline, convert_currency
from dotenv import load_dotenv
from google import genai
from google.genai import types
from models import AgentResponse
from pydantic import ValidationError
from rag import build_document_index, semantic_search

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("API key not provided")

client = genai.Client(api_key=api_key)
document_index = build_document_index(client)

def search_contract_documents(query: str):
    """Searches contract documents for relevant contractual clauses.

Use this tool when answering questions about termination notice periods,
confidentiality obligations, payment terms, or other contractual provisions.

Include the company name and relevant contractual topic in the search query.
Only use retrieved clauses belonging to the requested company.
If no relevant clause is found, report that the information is unavailable
rather than making assumptions."""
    print(f"[TOOL EXECUTED] search_contract_documents()")

    return semantic_search(client,query,document_index)

config = types.GenerateContentConfig(
    tools=[get_contract, calculate_notice_deadline, convert_currency, search_contract_documents],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(
        disable=True
    )
)
structured_config = types.GenerateContentConfig(
    response_mime_type="application/json",
    response_schema=AgentResponse
)

history = []
tool_registry = {
    "get_contract":get_contract,
    "calculate_notice_deadline":calculate_notice_deadline,
    "convert_currency":convert_currency,
    "search_contract_documents":search_contract_documents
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
            structured_question = (f"format the existing answer without changing its meaning or"
                                   f" introducing new information. If the success is false ensure the error"
                                   f" field has a useful message as to why."
                                   f" user_question:{question}, agent_response:{response.text}")
            structured_response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=structured_question,
                config=structured_config
            )
            response_text = structured_response.text
            if response_text:
                try:
                    validated_response = AgentResponse.model_validate_json(response_text)
                except ValidationError as error:
                    print(f"Invalid structured response: {error}")
                    break
                if validated_response.success:
                    print(validated_response.answer)
                else:
                    print(validated_response.error or validated_response.answer)
            else:
                print("No structured response received.")
            break