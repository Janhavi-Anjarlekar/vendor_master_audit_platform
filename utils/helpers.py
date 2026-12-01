def sanitize_sheet_name(name: str) -> str:
    name = name.replace("--", "").replace(" ", "_")
    return name[:31]