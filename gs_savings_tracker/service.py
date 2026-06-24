from datetime import datetime
import re

from utils.errors import ValidationError
from .helpers import summarize_items

from .sheet_manager import SheetManager

class SpreadSheetService(SheetManager):
    # NOTE: THIS SERVICE HANDLES ALL THE INTERACTIONS OF A SPREADSHEET, SPREADSHEET RELATED, EDI SA SHEET_MANAGER
    def __init__(self):
        super().__init__()
        
    def append_item(self, amount:str, note:str, date:datetime=None):
        print("Appending item to worksheet.")
        date = date or datetime.now()
        body = {
            "values": [[date.strftime("%m/%d/%Y"), amount, note]]
        }
        result = self.spreadsheets_api.values().append(
            spreadsheetId=self.spreadsheet_id,
            range=self.get_active_worksheet().title,
            valueInputOption="USER_ENTERED",
            insertDataOption="INSERT_ROWS",  # ensures new rows are added
            body=body
        ).execute()
        
        
        # 1. Grab the updated range string (e.g., "Sheet1!A36:C36")
        updated_range = result.get('updates').get('updatedRange')
        
        print("Updated range: %s", updated_range)
        # 2. Extract the very last number from that string
        # This regex looks for the last sequence of digits at the end of the string
        match = re.search(r'(\d+)$', updated_range)
        total_items = 0
        if match:
            total_items = int(match.group(1)) - 1
            print(f"Success! Total items in the sheet is now: {total_items}")
        else:
            print("Could not parse the row number.")
                
        print("Total items after append: %s", total_items)
        print(f"{result.get('updates').get('updatedCells')} cells appended.")
        return {
            "total_items": total_items
        }
    def read_items(self, head:int=None, tail:int=None, 
                   start_date:datetime=None, end_date:datetime=None) -> str:
        data = self.read_worksheet(head=head, tail=tail, start_date=start_date, end_date=end_date)
        
        # Use <pre> tag for monospaced, preformatted text alignment
        message = (
            f"<b>{self.get_active_worksheet().title}</b>\n"
            f"<pre>"
            f"{'ID':<5} {'Date':<12} {'Amount':<12} {'Notes'}\n"
        )
    
        for row in data:
            row.note = (
                row.note[:19] + "..."
                if len(row.note) > 22
                else row.note
            )
            message += (
                f"{str(row.id):<5} "
                f"{str(row.date):<12} "
                f"{str(row.amount):<12} "
                f"{row.note}\n"
            )

        message += "</pre>"
        return message
    
    def filter_items_by_date(self, start_date: datetime, end_date: datetime) -> str:
        data = self.read_worksheet(start_date=start_date, end_date=end_date)
        filtered_summary = summarize_items(data)
        
        message = (
            f"Filtered ({self.get_active_worksheet().title})\n"
            f"- Items: {filtered_summary['count']}\n"
            f"- Income: ₱{filtered_summary['income_total']:,.2f}\n"
            f"- Expense: ₱{filtered_summary['expense_total']*-1:,.2f}\n"
            f"- Net: ₱{filtered_summary['net_total']:,.2f}\n\n"
            f"Filter format: {start_date.month}/{start_date.day}/{start_date.year}-{end_date.month}/{end_date.day}/{end_date.year}" 
        )
        
        return message
        
    def delete_item(self, row_index: int) -> None:
        active_worksheet = self.get_active_worksheet()
        if row_index == 0:
            raise ValidationError("ID 0 is not allowed to be deleted")
        request = {
            "requests": [
                {
                    "deleteDimension": {
                        "range": {
                            "sheetId": active_worksheet.id,
                            "dimension": "ROWS",
                            "startIndex": row_index,
                            "endIndex": row_index + 1
                        }
                    }
                }
            ]
        }

        self.spreadsheets_api.batchUpdate(
            spreadsheetId=self.spreadsheet_id,
            body=request
        ).execute()