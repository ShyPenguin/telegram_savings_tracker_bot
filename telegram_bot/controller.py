from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes
from datetime import datetime


from config import NO_RESPONSE
from utils.errors import ValidationError

from .helpers import parse_filter_args, parse_items_get_args, check_has_date

from gs_savings_tracker import SpreadSheetService

from llm.service import LlmService
from google.genai import types, errors as google_errors

class TelegramController:
    def __init__(self):
        self.spreadsheet_service = SpreadSheetService()
        self.llm_service = LlmService(spreadsheet_service=self.spreadsheet_service)
        
    async def help(_, update:Update, _c: ContextTypes.DEFAULT_TYPE) -> None:
        message = "Available commands:\n\n" 
        message += (
            "Items Commands:\n"
            "/items_add <amount> <note> [date=<mm/dd/yyyy>] - Append a new savings entry\n"
            "/items_delete <id> - Deletes a saving\n"
            "/items_get [tail=<tail>] [head=<head>]  [month=<start,end>] [day=<start,end>] [year=<start,end>]- Lists items\n\n"
            
            "Worksheets Commands:\n"
            "/worksheets_add <title> - Add a new worksheet\n"
            "/worksheets_delete <title> - Delete a worksheet\n"
            "/worksheets_get - Lists all worksheet\n\n"
            
            "Active Worksheet Commands:\n"
            "/sheet [title] - Change active worksheet to selected title else shows active worksheet\n"
            "/summary [month=<start,end>] [day=<start,end>] [year=<start,end>] - Filter and Summarizes the active worksheet\n\n"
            
            "LLM Commands:\n"
            "/llm <message> - Interact with the Agentic LLM\n\n"
        
            "Other Commands:\n"
            "/help - Show this message\n"
        )
        
        await update.message.reply_text(message)
        
    #Arg: amount=str note=str
    async def items_add(self, update:Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not context.args or len(context.args) < 2:
            await update.message.reply_text(  
                "Usage: /items_add <amount> <note> [date=<mm/dd/yyyy>]\nExample: /items_add 250 groceries"
            )
            return

        try:
            amount = float(context.args[0])
        except ValueError as e:
            print(f"Invalid amount: {context.args[0]} - {e}")
            await update.message.reply_text("Amount must be a number.")  
            return
        
        no_amount = " ".join(context.args[1:])  # skips amount

        note = no_amount
        date = datetime.now()

        for prefix in ("date=", "d="):
            if prefix in no_amount:
                split_args = no_amount.split(prefix, 1)

                note = split_args[0].strip()
                date_str = split_args[1].strip()

                try:
                    date = datetime.strptime(date_str, "%m/%d/%Y")
                except ValueError:
                    await update.message.reply_text(
                        "Invalid date format.\nUse: mm/dd/yyyy"
                    )
                    return            
        
        print(f"note: {note} \namount: {amount:.2f}")
        self.spreadsheet_service.append_item(
            amount=amount,
            date=date,
            note=note
        )
        await update.message.reply_text("Item appended successfully.")  
    
    async def items_delete(self, update:Update, context:ContextTypes.DEFAULT_TYPE) -> None:
        if not context.args or len(context.args) > 1:
            await update.message.reply_text(  
                "Usage: /items_delete <id>\nExample: /items_delete 5"
            )
            return
        id = context.args[0]
        try:
            id = int(context.args[0])
        except ValueError as e:
            print(f"Invalid ID: {context.args[0]} - {e}")
            await update.message.reply_text("ID must be a number")
            return
        
        try:
            self.spreadsheet_service.delete_item(row_index=id)
        except ValidationError as e:
            print(f"Invalid ID: {context.args[0]} - {e}")
            await update.message.reply_text(f"{e}")
            return
        except Exception as e:
            print(f"Something went wrong: {e}")
            await update.message.reply_text(f"Something went wrong")
            return
                
        await update.message.reply_text("Item deleted successfully.\n(Kindly check the items again through /items_get)", parse_mode=ParseMode.HTML)
        
    async def items_get(self, update:Update, context:ContextTypes.DEFAULT_TYPE) -> None:
        try:
            head, tail = parse_items_get_args(context.args)
        except ValidationError as e:
            await update.message.reply_text("Head OR Tail not both.")
            return
        except Exception as e:
            if "invalid literal" in f"{e}":
                await update.message.reply_text("Head and Tail only accepts integer")
                await update.message.reply_text("Usage /items_get ([head=<head>] ^ [tail=<tail>])")
            return
        start_date = None
        end_date = None
        
        if check_has_date(context.args):
            try:    
                start_date, end_date = parse_filter_args(context.args)
            except ValidationError as ve:
                print(f"items_get Validation Error: {ve}")
                await update.message.reply_text(f"{ve}")
                return 
            except Exception as e:
                print(f"Error date: {e}")
                await update.message.reply_text(f"items_get Exception:\n"
                                                f"Usage /items_get [m=<start,end>] [d=<start,end>] [y=<start,end>]")
                return
        message = self.spreadsheet_service.read_items(head=head, tail=tail, 
                                                      start_date=start_date, end_date=end_date)
        
        await update.message.reply_text(message, parse_mode=ParseMode.HTML) 
            
    async def worksheets_add(self, update:Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        # Arg: title=str
        if not context.args:
            await update.message.reply_text(  
                "Usage: /worksheets_add <worksheet_title>\nExample: /worksheets_add Temporary_Sheet"
            )
            return
        title = context.args[0]
        
        if not (title.isalpha() or "_" in title):
            await update.message.reply_text("Worksheet title must only contain letters and underscores.")
            return
        
        try:
            self.spreadsheet_service.add_worksheet(title=title)
            self.spreadsheet_service.set_active_worksheet(title=title)
        except Exception as e:
            print(f"Error adding worksheet: {e}")
            message = "Something went wrong"
            if "already exists. Please enter another name." in str(e):
                message = f'"{title}" already exists. Please enter another name'
            return await update.message.reply_text(f"{message}")
        
        await update.message.reply_text(f"Sheet: {title} added successfully")
        
    async def worksheets_get(self, update:Update, _: ContextTypes.DEFAULT_TYPE) -> None:
        worksheets = self.spreadsheet_service.get_worksheets_title()
        message = "Sheets:\n"
        for name in worksheets:
            message += f"{name}\n"
            
        await update.message.reply_text(message)
        
    async def worksheets_delete(self, update:Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not context.args:
            await update.message.reply_text( 
                "Usage: /worksheets_delete <worksheet_title> \nExample: /worksheets_delete Sheet2"
            )
            return
        
        title = context.args[0]
        if title == self.spreadsheet_service.get_active_worksheet().title:
            message = (
                f"Cannot delete active worksheet\n"
                f"Change active worksheet to another worksheet\n"
                f"Example:\n"
                "/sheet {sheet_name}"
            )
            await update.message.reply_text(message)
            return
        
        try:
            self.spreadsheet_service.delete_worksheet(title=title)
        except ValueError as e:
            await update.message.reply_text(f"{e}")
            return
        
        await update.message.reply_text(f"Sheet: {title} deleted successfully")
    
    # Arg: m=<start[,end]> d=<start[,end]> y=<start[,end]>
    async def summary(self, update:Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        
        if not context.args:
            message = self.spreadsheet_service.summarize_worksheet()
            await update.message.reply_text(message)
            return
        
        try:
            start_date, end_date = parse_filter_args(context.args)
        except ValidationError as ve:
            print(f"Error parsing filter arguments: {ve}")
            await update.message.reply_text(f"{ve}")
            return 
        except Exception as e:
            print(f"Error parsing filter arguments: {e}")
            await update.message.reply_text("Usage:\n/filter m=<start,end> d=<start,end> y=<start,end> - Filter and summarize")
            return
        message = self.spreadsheet_service.filter_items_by_date(start_date, end_date)
        
        await update.message.reply_text(message)
            
    async def active_worksheet(self, update:Update, context:ContextTypes.DEFAULT_TYPE) -> None:
        
        if not context.args:
            await update.message.reply_text(  
                f"Active worksheet: {self.spreadsheet_service.get_active_worksheet().title}"
            )
            return
    
        if len(context.args) > 1:
            await update.message.reply_text(  
                "Usage: /active_worksheet <worksheet_title> \nExample: /active_worksheet Sheet2"
            )
            return 
            
            
        title = context.args[0]
        
        try:
            self.spreadsheet_service.set_active_worksheet(title)
        except ValueError as e:
            print(f"Error setting active worksheet: {e}")
            available_sheet_names = self.spreadsheet_service.get_worksheets_title()
            await update.message.reply_text(  
                f'Worksheet "{title}" does not exist.\n'
                f"Available worksheets:\n{'\n'.join(available_sheet_names)}"
            )
            return
        
        await update.message.reply_text(f"Active worksheet changed to: {self.spreadsheet_service.get_active_worksheet().title}")
        
    async def chat(self, update:Update, _: ContextTypes.DEFAULT_TYPE)-> None:
        print(f"NO_RESPONSE: {NO_RESPONSE}")
        chat_id = update.effective_chat.id
        print("Received LLM chat request for chat_id=%s.", chat_id)
        
        user_prompt = update.message.text
        contents = self.llm_service._get_request_contents(
            chat_id,
            types.Content(
                role="user",
                parts=[types.Part(text=user_prompt)],
            ),
        )
        
        for i in range(10):
            try:
                response = self.llm_service.generate_content(chat_id=chat_id, contents=contents)
            except google_errors.ServerError as e:
                print(f"Error in generating content: {e}")
                await update.message.reply_text(f"Error in generating content: {e.message}")
                return
            if response is not None:
                self.llm_service._store_conversation(chat_id, contents)
                if response == "":
                    print("NO_RESPONSE enabled; skipping Telegram response for chat_id=%s.", chat_id)
                    return
                print("Sending LLM response to Telegram for chat_id=%s.", chat_id)
                try:
                    await update.message.reply_text(
                        response,
                        parse_mode=ParseMode.HTML
                    )
                except Exception as e:
                    print("Failed to send LLM response for chat_id=%s.", chat_id)
                return
            if i == 9:
                self.llm_service._store_conversation(chat_id, contents)
                print("LLM response generation failed after retries for chat_id=%s.", chat_id)
                if not NO_RESPONSE:
                    await update.message.reply_text("Something went wrong")
                return
            print("LLM function-call loop continuing for chat_id=%s attempt=%s.", chat_id, i + 1)
        