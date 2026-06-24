from datetime import datetime
from .helpers import parser_args
from gs_savings_tracker.service import SpreadSheetService

class LlmTools:
    def __init__(self, spreadsheet_service: SpreadSheetService):
        self.spreadsheet_service = spreadsheet_service

    def read_items(self, head:int=None, tail:int=None, 
                   start_date:datetime=None, end_date:datetime=None):
        print(
            "Reading worksheet items via LLM tool. head=%s tail=%s start_date=%s end_date=%s",
            head,
            tail,
            start_date,
            end_date,
        )
        
        start_date = parser_args.parse_date(start_date)
        end_date = parser_args.parse_date(end_date)
        
        new_values = self.spreadsheet_service.read_worksheet(
            head=head,
            tail=tail,
            start_date=start_date,
            end_date=end_date,
        )
        
        message = (
            f"<b>{self.spreadsheet_service.get_active_worksheet().title}</b>\n"
            f"<pre>"
            f"{'ID':<5} {'Date':<12} {'Amount':<12} {'Notes'}\n"
        )
    
        for row in new_values:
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
        
        return {
            "success": True,
            "message": message
        }
    def append_item(self, amount:str, note:str, date: str | None = None):
        print("Appending worksheet item via LLM tool.")
        date = date or datetime.now()
        date = parser_args.parse_date(date)
        
        self.spreadsheet_service.append_item(
            amount=amount,
            note=note,
            date=date
        )
        message = "Item appended successfully."
        return {
            "success": True,
            "message": message
        }
        
    def delete_item_by_id(self, id:int) -> None:
        return self.spreadsheet_service.delete_item(
            row_index=id
        )
    
    def get_worksheets_title(self) -> list[str]:
        return self.spreadsheet_service.get_worksheets_title()
    
    def set_active_worksheet(self, title:str):
        return self.spreadsheet_service.set_active_worksheet(title=title)
    
    def summarize_worksheet(self, start_date: str | None = None, end_date: str | None = None) -> str:
        message = ""
        if start_date is None or end_date is None:
            message = self.spreadsheet_service.summarize_worksheet()
        else:
            start_date = parser_args.parse_date(start_date)
            end_date = parser_args.parse_date(end_date)
            message = self.spreadsheet_service.filter_items_by_date(
                start_date=start_date, end_date=end_date)
        
        return {
            "success": True,
            "message": message
        }