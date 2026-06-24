
from google import genai
from google.genai import types
import os
from dotenv import load_dotenv

from config import MAX_CONVERSATION, NO_RESPONSE
from gs_savings_tracker.service import SpreadSheetService
from llm.dispatcher import ToolDispatcher
from llm.gemini_runtime import GeminiToolRuntime
from llm.tools import LlmTools
from .prompt import system_prompt
from .schemas import available_functions

env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(env_path)

TOOL_CALL_MESSAGES = {
    "read_items": "Items fetched successfully.",
    "append_item": "Item appended successfully.",
    "delete_item_by_id": "Item deleted successfully.",
    "get_worksheets_title": "Worksheets fetched successfully.",
    "set_active_worksheet": "Active worksheet updated successfully.",
    "summarize_worksheet": "Worksheet summarized successfully.",
    "filter_item_by_date": "Items filtered successfully.",
}


class LlmService:
    def __init__(self, spreadsheet_service: SpreadSheetService):
        api_key = os.getenv("GEMINI_API_KEY")
        self.conversations = {}
        self.client = genai.Client(api_key=api_key)
        print("Initialized Gemini client for LLM service.")
        
        tools = LlmTools(spreadsheet_service)
        dispatcher = ToolDispatcher(tools=tools)
        self.gemini_runtime = GeminiToolRuntime(dispatcher=dispatcher)
            
    def generate_content(self, chat_id: int, contents: list[types.Content]):
        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents,
            config=types.GenerateContentConfig(
                tools=[available_functions], system_instruction=system_prompt
            ))
        # Store Gemini's response to conversation history.
        if response.candidates:
            for candidate in response.candidates:
                contents.append(candidate.content)
                print("Appended Gemini candidate to conversation for chat_id=%s: %s", chat_id, candidate.content)
                print("Stored Gemini candidate for chat_id=%s.", chat_id)
                
        if not response.function_calls:
            print("Gemini response has no function calls for chat_id=%s. Response content: %s", chat_id, response.text)
            print("Gemini returned final text response for chat_id=%s.", chat_id)
            return response.text

        for function_call in response.function_calls:
            print("Handling Gemini function call: %s.", function_call.name)
            result = self.gemini_runtime.handle(function_call)
            if (
                not result.parts
                or not result.parts[0].function_response
                or not result.parts[0].function_response.response
            ):
                raise RuntimeError(f"Empty function response for {function_call.name}")
            contents.append(result)
            if NO_RESPONSE:
                function_response = result.parts[0].function_response.response
                message = (
                    function_response
                    .get("result", {})
                    .get("message")
                )
                print("Function response: %s.", message)
                return message
        return

    def _get_request_contents(
        self,
        chat_id: int,
        user_content: types.Content,
    ) -> list[types.Content]:
        if MAX_CONVERSATION <= 0:
            return [user_content]

        contents = list(self.conversations.get(chat_id, []))
        contents.append(user_content)
        return self._trim_conversation(contents)

    def _store_conversation(self, chat_id: int, contents: list[types.Content]) -> None:
        if MAX_CONVERSATION <= 0:
            self.conversations.pop(chat_id, None)
            return
        self.conversations[chat_id] = self._trim_conversation(contents)

    def _trim_conversation(self, contents: list[types.Content]) -> list[types.Content]:
        if MAX_CONVERSATION <= 0:
            return []

        user_messages_seen = 0
        start_index = 0
        for index in range(len(contents) - 1, -1, -1):
            if contents[index].role == "user":
                user_messages_seen += 1
                if user_messages_seen == MAX_CONVERSATION:
                    start_index = index
                    break
        return contents[start_index:]

    def _get_tool_call_message(self, function_name: str, result: types.Content) -> str:
        response = result.parts[0].function_response.response
        if response.get("error"):
            return f"{function_name} failed."
        return TOOL_CALL_MESSAGES.get(function_name, "Tool call completed successfully.")
