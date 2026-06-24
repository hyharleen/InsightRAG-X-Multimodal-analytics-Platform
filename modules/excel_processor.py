import pandas as pd


def extract_excel_text(excel_path):

    try:
        sheets = pd.read_excel(excel_path, sheet_name=None)

        parts = []

        for sheet_name, df in sheets.items():
            parts.append(f"--- Sheet: {sheet_name} ---")
            parts.append(df.to_string(index=False))

        return "\n".join(parts)

    except Exception as e:
        print(e)

        return ""
