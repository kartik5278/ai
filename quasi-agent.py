from litellm import completion
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

def generate_response(messages: list[dict])->str:
    """Call LLM to get response"""
    response = completion(
        model='gemini/gemini-2.0-flash',
        api_key=api_key,
        messages=messages,
        max_completion_tokens=1024
    )

def extract_code_block(response: str )->str:
    """Extract code block from response"""
    if '```' not in response:
        return response
    
    code_block = response.split('```')[1].strip()

    if code_block.startswith('python'):
        code_block = code_block[6:]
    
    return code_block

def develop_custom_function():
   # Get user input for function description
   print("\nWhat kind of function would you like to create?")
   print("Example: 'A function that calculates the factorial of a number'")
   print("Your description: ", end='')

   function_description = input().strip()

   messages=[
       {
           "role": "system",
           "content": "You are a python expert.Help the use develop the function."
       }
   ]

   # first prompt
   messages.append({
       "role":"user",
       "content": f"Write a function that {function_description}. Output the function in a ```python code block```."
    })
   
   intial_function = generate_response(messages)

   # extract code block
   intial_function = extract_code_block(intial_function)

   print("==========INITIAL FUNCTION=======\n")
   print(intial_function)

   # assistant
   messages.append({
       "role": "assistant",
       "content": "\`\`\`python\n\n"+ intial_function + "\n\n \`\`\`"
   })

   #second prompt
   messages.append({
       "role": "user",
       "content": "Add comprehensive documentation to this function, including description, parameters, "
                 "return value, examples, and edge cases. Output the function in a ```python code block```."
   })

   documented_function = generate_response(messages)
   documented_function = extract_code_block(documented_function)
   print("\n=== Documented Function ===")
   print(documented_function)

     # Third prompt - Add test cases
   messages.append({
      "role": "user",
      "content": "Add unittest test cases for this function, including tests for basic functionality, "
                 "edge cases, error cases, and various input scenarios. Output the code in a \`\`\`python code block\`\`\`."
   })
   test_cases = generate_response(messages)
   # We will likely run into random problems here depending on if it outputs JUST the test cases or the
   # test cases AND the code. This is the type of issue we will learn to work through with agents in the course.
   test_cases = extract_code_block(test_cases)
   print("\n=== Test Cases ===")
   print(test_cases)

   # Generate filename from function description
   filename = function_description.lower()
   filename = ''.join(c for c in filename if c.isalnum() or c.isspace())
   filename = filename.replace(' ', '_')[:30] + '.py'

   # Save final version
   with open(filename, 'w') as f:
      f.write(documented_function + '\n\n' + test_cases)

   return documented_function, test_cases, filename

if __name__ == "__main__":


   function_code, tests, filename = develop_custom_function()
   print(f"\nFinal code has been saved to {filename}")

   
