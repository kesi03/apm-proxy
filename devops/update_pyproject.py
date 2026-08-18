import os
import toml

new_version = os.environ["NEW_VERSION"]

data = toml.load("pyproject.toml")
data["project"]["version"] = new_version

with open("pyproject.toml", "w", encoding="utf-8") as f:
    toml.dump(data, f)
