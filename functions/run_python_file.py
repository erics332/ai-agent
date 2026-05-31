import os
import subprocess
from google.genai import types

debug = False 
def run_python_file(working_directory, file_path, args=None):

    try:    
        working_dir_abs = os.path.abspath(working_directory)
        if debug: print(f"working dir abs: {working_dir_abs}")
        
        file_path_abs = os.path.normpath(os.path.join(working_dir_abs, file_path))
        if debug: print(f"file path abs: {file_path_abs}")

        #  do some checks

        if os.path.commonpath([working_dir_abs, file_path_abs]) != working_dir_abs:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if debug: print("file path is inside working directory") # probably won't get here becuase there might be an error and try/expect will catch

        
        if not os.path.isfile(file_path_abs):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if debug: print("file path is a directory") # probably won't get here becuase there might be an error and try/expect will catch

        if not file_path_abs.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        if debug: print(f"directory structure to create if necessary: {os.path.dirname(file_path_abs)}")
        
        os.makedirs(os.path.dirname(file_path_abs), exist_ok = True)
        if debug: ("full directory tree has been created, if necessary")
        
        #after the checks pass, do the thing
        command = ["python", file_path_abs]
        
        if args:
            command.extend(args)

        if debug: print(f"command to send is {command}")

        # subprocess returns a completed process object
        process_result = subprocess.run(
            command,
            capture_output=True, 
            cwd=working_dir_abs, 
            timeout=30, 
            text=True, 
            )


        output_string = ""
        
        if process_result.returncode !=0:
            output_string += f"Process exited with code {process_result.returncode}.\n"

        if process_result.stdout == "" and process_result.stderr == "":
            output_string += "No output produced.\n"
        else: 
            output_string += f"STDOUT: {process_result.stdout}\n STDERR: {process_result.stderr}"

        return output_string
    
    except Exception as e:
        print(f"Error: executing Python file: {e}")    


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a specified Python file within the working directory and returns its output",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(type=types.Type.STRING, description="file path to the python file that will be run; file path is relative to the directory path"),
            "args": types.Schema(type=types.Type.ARRAY, items=types.Schema(type=types.Type.STRING), description="Optional list of arguments to pass to the Python script")
        },
        required = ['file_path']
    ),
)