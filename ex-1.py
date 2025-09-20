from dotenv import load_dotenv
from litellm import completion
import os
import re
import json

# Load environment variables from the .env file
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

def generate_response(messages: list[dict]) ->str :
    response = completion(
        model="gemini/gemini-2.0-flash",
        messages=messages,
        max_tokens=1024,
        api_key= api_key
    )
    return response.choices[0].message.content

def extract_markdown_block(message: str, action:str)->str:
    pattern = rf"```{re.escape(action)}\s*(.*?)\s```"

    match = re.search(pattern, message, re.DOTALL)

    if match:
        return match.group(1).strip()
    return ""

def parse_action(response:str)->dict:
    """Parse the LLM response into a structured action dictionary."""
    try:
        response = extract_markdown_block(response,"action")
        response_json = json.loads(response)
        if "tool_name" in response_json and "args" in response_json:
            return response_json
        else:
            return {
                "tool_name": "error",
                "args": {
                    "message": "You must respond with JSON tool Invocation."
                }
            }
    except json.JSONDecodeError:
        return {
            "tool_name": "error",
            "args": { "message": "Invalid JSON response. You must respond with a JSON tool invocation."}
        }



def list_files()->list[str]:
    return os.dir('.')

def read_file(file_name:str)->str:
    try:
        with open(file_name,'r') as f:
            content = f.read()
            return content
    except FileNotFoundError:
        return f"Error: The file '{file_name}' was not found."

def terminate(message: str):
    """
    Terminates the agent's execution loop with a final message.
    Args:
        message (str): The message to print before exiting.
    """
    print(f"Agent is terminating: {message}")

agent_rules=[
    {
        "role": "system",
        "content": """
            You are an AI Agent that can perform a task using these avaailable tools.

            Available Tools:
            - list_files() -> List[str] : lists all files in the current directory
            - read_file(file_name:str) -> str : read the content of the file
            - terminate(message: str) -> str : End the agent loop and print the summary to the user

            If a user asks about files, list them before reading it.

            Every response must be in this format:
                ```action
                {
                    "tool_name": "insert tool name",
                    "args" : {...fill in any required arguments here...}
                }```
        """
    }
]

memory=[
    {
        "role": "user",
        "content":"What files are in this directory ?"
    },
    {
        "role": "assistant",
        "content":"```action\n{\"tool_name\" : \"list_files\", \"args\": {}\n```"
    },
    {
        "role": "user",
        "content": "[\"agent.py\",\"quasi-agent.py\", \"ex-1.py\",\"venv\"]"
    },
    {
        "role": "user",
        "content": "Please read quasi-agent.py file."
    }
]


iterations = 0
max_iterations = 10
while iterations < max_iterations:
    prompt = agent_rules + memory

    print("Agent Thinking....")
    response = generate_response(prompt)
    print(f"Agent response: {response}")

    action= parse_action(response)

    result = "Action Executed"

    if action["tool_name"] == "list_files":
        result = {"result" : list_files()}
    elif action["tool_name"] == "read_file":
        result = {"result": read_file(action["args"]["file_name"])}
    elif action["tool_name"] == "error":
        result = {"result": action["args"]["message"]}
    elif action["tool_name"] == "terminate":
        print(action["args"]["message"])
        break
    else:
        result = {"error":"Unknown action: "+action["tool_name"]}

    print(f"Action result: {result}")

    memory.extend([
        {
            "role": "assistant",
            "content": response
        },
        {
            "role": "user",
            "content": json.dumps(result)
        }
    ])
     # 6. Check termination condition
    if action["tool_name"] == "terminate":
        break

    iterations += 1