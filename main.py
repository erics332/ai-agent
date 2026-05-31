# I had this in a different order originally
# then I copied in the recommended order and details, because later exercised build on this

import os # this is a standard library
import argparse #this is a standard library? we use ArgumentParser object

from dotenv import load_dotenv 

# import google.genai as gg
# we could also say <from google import genai> Google is the namespace and genai is the library
from google import genai
from google.genai import types
# this library contains Client class and types module

from prompts import system_prompt

from call_function import available_functions, call_function 

def main():
    
    # ----------- one-time setup -------------

    # First we parse the arguments provide in the command line when calling main.py
    
    # parser is an instances of argparse.ArgumentParser() class
    parser = argparse.ArgumentParser(description="Chatbot")  
    # if you run provide argument -h, it will provide this description of the function
    
    # with .add_argument we can start taking the user input and parsing that into whatever
    # this takes the first positional argument and calls it user_prompt
    parser.add_argument("user_prompt", type=str, help="User prompt") 
    # "user_prompt" is the name for the field we will shown in the help message. "User Prompt" is the description for the field

    #this creates an optional argument, and sets its value to True if present
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    
    args = parser.parse_args() 
    # parser_parse_args() is an method that outputs an object containing the arguments we have just defined
    # we are assigning that to variable args 
    # above we defined an argument called "user_prompt"
    # we can access it with `args.user_prompt`
    
    if args.verbose:
        print(f"user prompt is: {args.user_prompt}")


    
    load_dotenv()
    # load_dotenv() puts values from .env into the process environment
    
    api_key = os.environ.get("GEMINI_API_KEY")
    # os.environ.get() reads values from the process environment


    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable not set")


    #** We create a CLIENT. this is our authenticated connection to the Google Gemini API
    # Client is an object
    client = genai.Client(api_key=api_key)
   


    # we declare a MESSAGES variable and assign it to a list of objects of types.Content. (content being each message going back and forth)
    # this Content object has attributes of 'role' (string) and 'parts' (object of types.Part)
    # types.Part object has  attribute of 'text' and other things too 
    # Parts allows you to specify each content types, such as text, images, et al
    # so in list messages, each element is a message described by types.Content()
    # each message has a role and parts (describing the building blocks of the content)
    
    # when we send content to the model, we send this list of messages
    # this is what messages looks like when we first build it. After, we will keep adding on to it.
    messages = [types.Content(
                                role="user", 
                                parts=[types.Part(text=args.user_prompt)]
                             )
                ] 

    # --- now we do the loop where we call the LLM with the first prompt, build up the responses, and keep doing it until we get a final answer"

    for _ in range (20):
        if args.verbose:
            print(f'calling LLM with messages list:\n {messages}')
        
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(system_instruction=system_prompt, 
                                            temperature = 0.5,
                                            tools=[available_functions]
                                            ),
        )

        # client is an object (an instance of genai.Client)
        # client.models is an attribute of that object — itself another object that groups model-related operations
        # client.models.generate_content(...) is a method call on that models object — it executes, hits the Gemini API over the network, and returns a response
        # response = ... captures the return value, which is also an object — one that has attributes like .text, .function_calls, .usage_metadata, etc.
    

        # client.models.generate_content() takes many possible arguments. 3 that we pass below are model, contents, config
        # in contents, we pass messages, which is the variable containing the list of messages, each of a types.content()
        # in config, we pass config details via an object of type Types.GenerateContentConfig
            # the args to GenereateContentConfig() include system_instructions, temperature, and tools
            # system_instruction is a string that we make up ourselves, anything we may want pass everytime, like instructions, parameters, constraints
            # tools is one of the arguments to the GenerateContentConfig constructor. This is a list of function declarations

        #  generate_content returns gets generate_contents.response object that we assign to RESPONSE
        # Response has attributes such as .usage_metadata; .function_calls; .text


        if response.usage_metadata is None:
            raise RuntimeError("looks like a failed API request")


        if args.verbose:
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")


        # ---- whatever the response is, we append it to messages ----

        # response object will have a .candidates attribute, which is a list of responses
        # there will likely only be one response
        # it is of type types.Content; so we can add that to our list directly

        for candidate in response.candidates:
            messages.append(candidate.content)

        # --- if it's a function, we run the function, get the results, add it to messages, and loop again
        # --- if it's a text response, we break out and we're done


        # the response from the LLM could either be text or function calls
        # there is convenience attribute for that: response.function_calls and response.text
        # but also, same will show up as type of part in the parts list attribute of Content object of Candidate object of Response (exhausting)
        #the part will either be a functional call or text
        
        # response.function_calls is itself a list of objects, each of type FunctionCall
        # each of these objects has attributes of .name and .args

        # we check if function_calls has exists; if it does it's a list; it probably has one function_call, but could have more

        # --- inside the main loop, we have an inner loop that runs all the function calls from one response, puts all the outputs together ....
        # and adds a content object to messages

        if response.function_calls: 

            if args.verbose:
                print(f"LLM returned this list of function calls: \n {response.function_calls}")

            function_results_list = []
            # whatever the function call(s), we will execute them in a loop, and save the results here


            # this is the tricky part
            # we are adding to the message list a types.content object
            # function_call_result will return an types.content object
            # but, the model could tell us to run multiple functions
            # so, for each function, we run it, we get back the types.content object, we strip out the part[0], we make a list of those parts, 
            # then to messages we add a content object using that list as contentwhy d

            
            for fn_call in response.function_calls:

                
                function_call_result = call_function(fn_call, args.verbose) 
                # for each fn_call (which is an object containing both the name of the function we should call and the args we should pass to it), ...
                # that is present in response.function_calls, which we get back as part of the response from the LLM ... 
                # we are passing that as an argument to our own function call_function, which calls the function and returns the resulting output
                
                # call_function returns an object of types.Content (which would be an object holding the output of the function we called)
                # we are assigning this returned object to variable function_call_result
                # so we're not going through the list of returned function calls and just storing them somewhere else. We are executing each one.
                # it includes an attributes tree that goes out to function_call_result (an object). parts . function_response (an object). response (the text? results)


                # test if .parts is empty
                if not function_call_result.parts: 
                    raise Exception(".parts list in returned content object is empty")

                #  test that the .function_response property of the first item in the list of parts is not None
                if function_call_result.parts[0].function_response is None: 
                    raise Exception("function response of first part in returned content object is None")
                
                # then test if the actual response is None
                if function_call_result.parts[0].function_response.response is None:
                    raise Exception("response in function response of first part in returned content object is None")

                # if we got this far, we know that *some* response came in
                function_results_list.append(function_call_result.parts[0])

                # this is tricky
                # call_function returns a types.Content object
                # this object contains a list of part objects
                # we are stripping out parts[0], which is a parts object
                # we are adding this parts object to the list function_call_results
                # we are putting this list into a new types.Content Object, which takes a list of parts
                # and adding this new types.Content object to our messages list

                if args.verbose:
                       print(f"-> {function_call_result.parts[0].function_response.response}")


            # when the inner loop finished, we will have an updated function_call_results_list
            # we create one new object with it, and get back to our outer loop 
            # wrap function_results_list in a Content and append to messages
            messages.append(types.Content(role="user", parts=function_results_list))


        else:
            print(response.text)
            # if there are no function_call_results.function_calls, there will be .text, so print that out here
            break # we're done


    else: # in a for/else, if the loop finishes all it iterations without having any reason to break out, code then executes the else clause
        # ran out of iterations
        print("Max iterations reached without a final answer")
        sys.exit(1)



if __name__ == "__main__":
    main()




