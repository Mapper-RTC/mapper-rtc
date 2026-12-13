import re


def normalize_lc116_code(code):
    code = code.strip()

    if re.fullmatch(r"\d{1,2}(\.\d{1,2}){1,2}", code):
        parts = code.split(".")
    elif re.fullmatch(r"\d{4}|\d{6}", code):
        parts = [code[i:i + 2] for i in range(0, len(code), 2)]
    else:
        return None

    if int(parts[0]) == 0 or int(parts[1]) == 0:
        return None

    return ".".join(part.zfill(2) for part in parts)


def normalize_nbs_code(code):
    code = code.strip()

    if re.fullmatch(r"\d\.\d{4}\.\d{2}\.\d{2}", code):
        return code

    if re.fullmatch(r"\d{9}", code):
        return f"{code[0]}.{code[1:5]}.{code[5:7]}.{code[7:9]}"

    return None


def normalize_six_digit_code(code):
    code = code.strip()

    if not code.isdigit() or len(code) > 6 or int(code) == 0:
        return None

    return code.zfill(6)
