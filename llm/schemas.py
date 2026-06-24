from google.genai import types

schema_read_items = types.FunctionDeclaration(
    name="read_items",
    description=(
        "Reads items from the active spreadsheet worksheet. "
        "Can return the latest records, earliest records, "
        "or filter by date range."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "head": types.Schema(
                type=types.Type.INTEGER,
                description=(
                    "Returns the earliest N records "
                    "(oldest spreadsheet entries)."
                ),
            ),
            "tail": types.Schema(
                type=types.Type.INTEGER,
                description=(
                    "Returns the most recent N records "
                    "(latest spreadsheet entries)."
                ),
            ),
            "start_date": types.Schema(
                type=types.Type.STRING,
                description=(
                    "Start date filter in YYYY-MM-DD format."
                ),
            ),
            "end_date": types.Schema(
                type=types.Type.STRING,
                description=(
                    "End date filter in YYYY-MM-DD format."
                ),
            ),
        },
    ),
)

schema_append_item = types.FunctionDeclaration(
    name="append_item",
    description=(
        "Adds a new financial transaction record to the "
        "currently active spreadsheet worksheet."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "amount": types.Schema(
                type=types.Type.STRING,
                description=(
                    "The transaction amount. "
                    "Transaction amount as a signed decimal string. "
                    "Expenses MUST be negative. Income MUST be positive. "
                    "Must be a decimal number string with up to 2 decimal places. "
                    "Examples: '1500.00', '-250.50', '99.99'"
                ),
            ),
            "note": types.Schema(
                type=types.Type.STRING,
                description=(
                    "A note or description for the transaction."
                ),
            ),
            "date": types.Schema(
                type=types.Type.STRING,
                description=(
                    "Optional transaction date in YYYY-MM-DD format. "
                    "If omitted, the current date will be used."
                ),
            ),
        },
        required=["amount", "note"],
    ),
)

schema_summarize_worksheet = types.FunctionDeclaration(
    name="summarize_worksheet",
    description=(
        "Get a worksheet summary.\n"
        "\n"
        "For date filtering, ALWAYS provide BOTH start_date and end_date "
        "in YYYY-MM-DD format.\n"
        "\n"
        "Examples:\n"
        "- 'today' => start_date=2026-05-31, end_date=2026-05-31\n"
        "- 'yesterday' => start_date=2026-05-30, end_date=2026-05-30\n"
        "- 'this month' => start_date=2026-05-01, end_date=2026-05-31\n"
        "- 'March' => start_date=2026-03-01, end_date=2026-03-31\n"
        "\n"
        "If the user does not specify a date range, do not provide "
        "start_date or end_date."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "start_date": types.Schema(
                type=types.Type.STRING,
                description=(
                    "Optional start date for filtering. "
                    "Use ISO format YYYY-MM-DD."
                ),
            ),
            "end_date": types.Schema(
                type=types.Type.STRING,
                description=(
                    "Optional end date for filtering. "
                    "Use ISO format YYYY-MM-DD."
                ),
            ),
        },
    ),
)
available_functions = types.Tool(
    function_declarations=[schema_read_items, schema_append_item, schema_summarize_worksheet],
)