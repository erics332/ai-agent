import os
from google.genai import types


def get_files_info(working_directory, directory="."):
    try:
        #print(f"inputs: {working_directory}, {directory}")
        working_dir_abs = os.path.abspath(working_directory)
        #print(f"working dir: {working_dir_abs}")
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        #print(f"target dir: {target_dir}")


        
        if os.path.commonpath([working_dir_abs, target_dir]) != working_dir_abs:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
            # couldn't we also check this simply by checking if the target dir path begins with the working dir path?

        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        directory_contents = ""
        for item in os.listdir(target_dir):
            filepath = os.path.join(target_dir, item)
            directory_contents += f"- {item}: file_size={os.path.getsize(filepath)} bytes, is_dir={os.path.isdir(filepath)}\n"
        
        return directory_contents
    
    except Exception as e:
        print(f"Error: {e}")

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)