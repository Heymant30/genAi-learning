from openai import OpenAI
from dotenv import load_dotenv
import requests
import json
load_dotenv()

client = OpenAI()

def get_weather(city: str):
    url = f"https://wttr.in/{city}?format=%C+%t"
    apiResponse = requests.get(url)

    if apiResponse.status_code == 200:
        return f"THe weather in city ${city} is {apiResponse.text}."
    return "something went wrong"

available_tools = {
    "get_weather": {
        "fn": get_weather,
        "description": "Takes city as an input and returns the current weather for the city."
    }
}

user_query = input('> ')

system_prompt = f"""
    Your are an helpfull AI Assistant who is specialised in resolving user query.
    You wokr on start, plan, action and observe mode.
    for the given query and available tools, plan the step by step execution, based on the planning
    select the relevant tool from the available tool.
    wait for the observation and based on the observation from the tool resolve the suer query

    Rules:
    - Follow the Output JSON Format.
    - Always perform one step at a time and wait for the next input
    - Carefully analyse the user query
    
    Output JSON Format:
    {{
        "step": "string",
        "content": "srting",
        "function": "the name of function if step is function",
        "input": "The input parameter for the function"
    }}

    Available Tools:
    -- get_weather : Takes city as input and returns the current weather of that city.

    Example: 
    User Query: What is the weather of new york?
    Output: {{ "step": "plan", "content": "The user is interested in weather data of new york" }}
    Output: {{ "step": "plan", "content": "From the available tools i should call get_weather" }}
    Output: {{ "step": "action", "function": "get_weather", "input": "New York" }}
    Output: {{ "step": "observe", "output": "12 degree cel" }}
    Output: {{ "step": "output", "content": "The weather of new york is around 12 degrees." }}
"""

messages = [
    {
        "role": "system",
        "content": system_prompt
    }
]
messages.append({ "role": "user", "content": user_query})
while True:
    response = client.responses.create(
        model="gpt-5-nano",
        input=messages
    )

    parsed_output = json.loads(response.output_text)
    messages.append({ "role": "assistant", "content": json.dumps(parsed_output) })

    if parsed_output.get("step") == "plan":
        print(f"thinking:::: {parsed_output.get('content')}")
        continue

    if parsed_output.get("step") == "action":
        tool_name = parsed_output.get("function")
        tool_input = parsed_output.get("input")

        if available_tools.get(tool_name):
            output = available_tools[tool_name]["fn"](tool_input)
            messages.append({
                "role": "assistant",
                "content": json.dumps({
                    "step": "observe",
                    "output": output
                })
            })
            continue
    if parsed_output.get("step") == "output":
        print(f": {parsed_output.get('content')}")
        break
