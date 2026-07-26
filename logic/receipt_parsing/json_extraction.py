import json
import re


def parse_json_dict_from_text(full_text: str) -> dict:
    match = re.search(r'```json\n(.*)\n```', full_text, re.DOTALL)
    json_text = match.group(1) if match else full_text
    return json.loads(json_text)
