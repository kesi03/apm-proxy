import os
import re
import toml

input_version = os.environ["INPUT_VERSION"]

data = toml.load("pyproject.toml")
current_version = data["project"]["version"]

if re.match(r"^\d+\.\d+\.\d+$", input_version):
    new_version = input_version
else:
    major, minor, patch = map(int, current_version.split("."))
    if input_version == "patch":
        patch += 1
    elif input_version == "minor":
        minor += 1
        patch = 0
    elif input_version == "major":
        major += 1
        minor = 0
        patch = 0
    else:
        raise SystemExit(f"Invalid version input: {input_version}")
    new_version = f"{major}.{minor}.{patch}"

output_file = os.environ["GITHUB_OUTPUT"]
with open(output_file, "a", encoding="utf-8") as f:
    f.write(f"new_version={new_version}\n")
