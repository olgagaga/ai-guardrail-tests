"""Guard: the model sometimes leaves out the list of findings, so the schema demands one."""
_ITEM = {"type": "object", "properties": {"finding": {"type": "string"}, "quote": {"type": "string"}},
         "required": ["finding", "quote"], "additionalProperties": False}

def _schema(props):
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}

BEFORE = _schema({"findings": {"type": "array", "items": _ITEM, "minItems": 3}})
AFTER = _schema({"status": {"type": "string", "enum": ["none_found", "found"]},
                 "findings": {"type": "array", "items": _ITEM}})

def allows(schema, reply):
    """Just enough validation for these two schemas: required keys, enum and minimum length."""
    for key in schema["required"]:
        if key not in reply:
            return False
        rule = schema["properties"][key]
        if "enum" in rule and reply[key] not in rule["enum"]:
            return False
        if len(reply[key]) < rule.get("minItems", 0):
            return False
    return True
