# Savings Tracker Telegram Bot

A telegram bot for tracking savings and expenses using Google Sheets

The bot allows you to:

- Add savings/expense entries
- Delete entries
- View entries
- Create and manage worksheets
- Switch active worksheets
- Generate summaries
- Filter entries by date
- Use LLM for commands

Built with:

- Python
- python-telegram-bot
- Google Sheets API
- Google GenAI (for LLM)

## Features

### Item Management

- Add Items
- Delete Items
- View Items

### Worksheet management

- Create worksheets
- Delete worksheets
- List worksheets
- Change active worksheet

### Reports

- Worksheet summaries
- Data filtering

### LLM

- read items
- append items
- summarize worksheet

## Projects Structure

`telegram_bot/main.py`
Responsible for:

- Building the Telegram application
- Registering command handlers
- Starting polling

`telegram_bot/controller.py`
Contains:

- Telegram command handlers
- Input validation
- User responses
- Communication with `SpreadSheetService`

`gs_savings_tracker`
Responsible for:

- Google Sheets API integration
- Worksheet management
- Item CRUD operations
- Filtering and summaries
  Contains:
- `gs_savings_tracker/sheet_manager.py` - contains SheetManager Class (an abstract class that initialize google spreadsheet api and worksheet commands)
- `gs_savings_tracker/service.py` - contains SpreadSheetService Class (a class that extends to SheetManager Class and item commands)
- `gs_savings_tracker/models/savings.py` - contains Savings Class (reflects the table and columns inside the sheet)

## Requirements

- Python 3.10+
- Telegram Bot Token
- Google Cloud Service Account
- Google Sheets API enabled

## Installation

### 1. Install uv

Official installation guide:
[uv Documentation](https://docs.astral.sh/uv/getting-started/installation)

#### Linux/macOS

```
curl -LsSf https://astral.sh/uv/install.sh | sh
```

#### Windows(PowerShell)

```
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Clone the repository

```
git clone https://github.com/ShyPenguin/telegram_savings_tracker_bot
cd telegram_savings_tracker_bot
```

### 3. Install dependencies

```
uv sync
```

### 4. Activate virtual environment

#### Linux / macOS

```
source .venv/bin/activate
```

#### Windows(PowerShell)

```
.venv\Scripts\activate
```

## Telegram Bot Setup

### 1. Create a Telegram bot

Use Telegram's BotFather:
[BotFather](https://t.me/BotFather)
Create a bot and copy the bot token.

### 2. Create `.env`

```
TELEGRAM_API_KEY=your_telegram_bot_token
```

## Google Sheets Setup

### 1. Create a Google Cloud Project

Go to:
[Google Cloud Console](https://console.cloud.google.com/welcome)

### 2. Enable Google Sheets API

Enable:

- Google Sheets API

### 3. Create a Servuce Account

1. Create a Service Account
2. Download the JSON credentials file
3. Store it securely

### 4. Share your SpreadSheet

Share your Google Spreadsheet with the service account email.
Example

```
my-service-account@project-id.iam.gserviceaccount.com
```

Give it Editor permission.

## Running the Bot

```
uv run main.py
```

or after activating the virtual envrionment:

```
python main.py
```

Expected output:

```
Savings tracker bot is running...
```

## Telegram Commands

### Help

- `/help` - Displays all available commands

### Item Commands

| Command                                                                                     | Alias | Description                                                                                       |
| ------------------------------------------------------------------------------------------- | ----- | ------------------------------------------------------------------------------------------------- |
| `/items_add <amount> <note> [date=<mm/dd/yyyy>]`                                            | `/ia` | Add an entry to the active worksheet. Positive amounts are income; negative amounts are expenses. |
| `/items_get [head=<n>] [tail=<n>] [month=<start,end>] [day=<start,end>] [year=<start,end>]` | `/ig` | List entries. Defaults to the latest 10 entries.                                                  |
| `/items_delete <id>`                                                                        | `/id` | Delete an entry by the ID shown in `/items_get`.                                                  |

Examples:

```text
/ia 1000 salary
/ia -250 groceries
/ia -120 coffee date=05/31/2026
/ig
/ig tail=20
/ig head=5
/ig month=5 year=2026
/ig month=5,6 year=2026
/id 4
```

Short filter aliases are also supported:

```text
/ig t=20
/ig h=5
/ig m=5 y=2026
/ig d=1,15 m=5,6 y=2026,2027
```

### Worksheet Commands

| Command                      | Alias | Description                                                      |
| ---------------------------- | ----- | ---------------------------------------------------------------- |
| `/worksheets_add <title>`    | `/wa` | adds a worksheet                                                 |
| `/worksheets_delete <title>` | `/wd` | deletes an existing worksheet (can't delete an active worksheet) |
| `/worksheets_get`            | `/wg` | lists all worksheets                                             |

Examples:

```text
/wa Temporary
/wd Temporary
/wg
```

### Active Worksheet Commands

| Command                                                             | Alias  | Description                                                   |
| ------------------------------------------------------------------- | ------ | ------------------------------------------------------------- |
| `/sheet [title]`                                                    | `/s`   | Show the active worksheet, or switch to a worksheet by title. |
| `/summary [month=<start,end>] [day=<start,end>] [year=<start,end>]` | `/sum` | Summarize the active worksheet, optionally filtered by date.  |

```text
/sheet
/sheet May_2026
/summary month=5 year=2026
/sum m=5,6 y=2026
```

## Environment Variables

```
TELEGRAM_API_KEY=your_telegram_bot_token
SPREADSHEET_URL=your_spreadsheet_url
```

## Credentials

Place your Google Service Account at:

- `auth/service_credentials.json`

### Help And AI

| Command          | Alias | Description                          |
| ---------------- | ----- | ------------------------------------ |
| `/help`          | `/h`  | Show available commands in Telegram. |
| `/llm <message>` | `/l`  | Talk to the LLM controller           |

add a Gemini API key to `.env`.

```env
GEMINI_API_KEY=your_gemini_api_key
```

## Notes

- Item refer to transaction
- Item with negative amount is an expense
- Worksheet refers to the sheet inside the spreadsheet file
- summary only works on the active worksheet
