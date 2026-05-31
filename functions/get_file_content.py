import os
from agent_config import MAX_CHARS
from google.genai import types

# given a working directory and a file path, returns up to the first 1000 characaters of the file
def get_file_content(working_directory, file_path):
    try:    
        working_dir_abs = os.path.abspath(working_directory)
        file_path_abs = os.path.normpath(os.path.join(working_dir_abs, file_path))
        
        if os.path.commonpath([working_dir_abs, file_path_abs]) != working_dir_abs:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(file_path_abs):
            return f'Error: File not found or is not a regular file: "{file_path_abs}"'

        with open(file_path_abs, "r") as f:
            content = f.read(MAX_CHARS)
            #check whether the first max_chars read was the entirety of the file

            # what is the difference between checking for True/False and checking for existence
            # is with NOT like a loop where the variables inside stay local?

            if f.read(1):
                content += f'\n[...File "{file_path}" truncated at {MAX_CHARS} characters]'

        return content

    except Exception as e:
        print(f'Error: {e}')    

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="given a working directory and a file path, returns up to the first 1000 characaters of the file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(type=types.Type.STRING, description="file path to the file that will be read; file path is relative to the directory path"),
        },
        required = ['file_path']
    ),
)
