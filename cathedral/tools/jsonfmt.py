"""Compact JSON writer: dicts are indented, lists of scalars / lists of short lists stay on one line."""
import json

def _inline(v):
    if isinstance(v, list):
        return all(not isinstance(x, (dict, list)) or (isinstance(x, list) and all(not isinstance(y, (dict, list)) for y in x)) for x in v)
    return not isinstance(v, dict)

def dumps(obj, ind=0, step=2):
    pad, pad2 = " " * ind, " " * (ind + step)
    if isinstance(obj, dict):
        if all(_inline(v) for v in obj.values()) and len(json.dumps(obj)) < 150:
            return json.dumps(obj)
        items = [f'{pad2}{json.dumps(k)}: {dumps(v, ind + step)}' for k, v in obj.items()]
        return "{\n" + ",\n".join(items) + f"\n{pad}}}"
    if isinstance(obj, list):
        if _inline(obj) and len(json.dumps(obj)) < 150:
            return json.dumps(obj)
        return "[\n" + ",\n".join(pad2 + dumps(v, ind + step) for v in obj) + f"\n{pad}]"
    return json.dumps(obj)
