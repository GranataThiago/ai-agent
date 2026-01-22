import os
import argparse
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

def main():
    if api_key == None:
        raise RuntimeError("api_key not set")

    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    config=types.GenerateContentConfig(
        tools=[available_functions],
        system_instruction=system_prompt,
        temperature=0
    )
    success_output = False
    for _ in range(20):
        response = client.models.generate_content(model="gemini-2.5-flash", contents=messages, config=config)

        if response.function_calls == None or len(response.function_calls) == 0:
            print(response.text)
            success_output = True
            break

        for candidate in response.candidates:
            messages.append(candidate.content)

        if response.usage_metadata == None:
            raise RuntimeError("Error: Agent Request failed")

        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        function_results = []

        for call in response.function_calls:
            function_call_result = call_function(call, verbose=args.verbose)

            if (
                function_call_result.parts == None
                or function_call_result.parts[0].function_response == None
                or function_call_result.parts[0].function_response.response == None
            ):
                raise Exception("Error: empty response")
            function_results.append(    types.Part(
                text=json.dumps(function_call_result.parts[0].function_response.response)
            ))
            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")

        messages.append(types.Content(role="user", parts=function_results))

    if not success_output:
        raise RuntimeError("Error: Agent Request failed")

if __name__ == "__main__":
    main()
