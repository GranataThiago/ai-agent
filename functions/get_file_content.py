import os
from google.genai import types

def get_file_content(working_directory, file_path):
    working_dir_abs = os.path.abspath(working_directory)
    target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))

    valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
    if not valid_target_file:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(target_file):
        return f'Error: File not found or is not a regular file: "{file_path}"'

    contents = ""

    with open(target_file, "r") as file:
        contents += file.read(10000)

        if file.read(1):
            contents += f'[...File "{file_path}" truncated at 10000 characters]'

    return contents

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Get file content in a directory relative to the working directory, capped to 10000 characters",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file relative to the working directory",
            ),
        },
    ),
)
