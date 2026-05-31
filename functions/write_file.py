
import os
from google.genai import types


def write_file(working_directory, file_path, content):
    
    try:    
        working_dir_abs = os.path.abspath(working_directory)
        print(f"working dir abs: {working_dir_abs}")
        
        file_path_abs = os.path.normpath(os.path.join(working_dir_abs, file_path))
        print(f"file path abs: {file_path_abs}")

        
        if os.path.commonpath([working_dir_abs, file_path_abs]) != working_dir_abs:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        else: print("file path is inside working directory")

        
        if os.path.isdir(file_path_abs):
            return f'Error: Cannot write to "{file_path}" as it is a directory'
        else: print("file path is a directory")

        print(f"directory structure to create if necessary: {os.path.dirname(file_path_abs)}")
        os.makedirs(os.path.dirname(file_path_abs), exist_ok = True)
        print("full directory tree has been created, if necessary")
        
        with open(file_path_abs, "w") as f:
            f.write(content)
        
        print("content overwritten")
        
            
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written) \n'
    
    except Exception as e:
        print(f'Error: {e}')  


schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="given a working directory and a file path, writes content to that file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(type=types.Type.STRING, description="file path to the python file that will be run; file path is relative to the directory path"),
            "content": types.Schema(type=types.Type.STRING, description="this is the content that gets written to the specified file"),
        },
        required=["file_path", "content"]
    ),
)