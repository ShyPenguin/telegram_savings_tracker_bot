from .tools import LlmTools
from google.genai import types


class ToolDispatcher:
    def __init__(self, tools: LlmTools):
        self.function_map = {
            "read_items": tools.read_items,
            "append_item": tools.append_item,
            "summarize_worksheet": tools.summarize_worksheet,
            # "delete_item_by_id": tools.delete_item_by_id,
            # "get_worksheets_title": tools.get_worksheets_title,
            # "set_active_worksheet": tools.set_active_worksheet,
            # "filter_item_by_date": tools.filter_item_by_date,
        }

    def dispatch(self, function_call: types.FunctionCall):
        if function_call.name not in self.function_map:
            print("Unknown LLM function call requested: %s.", function_call.name)
            raise ValueError(
                f"Unknown function: {function_call.name}"
            )

        fn = self.function_map[function_call.name]
        print("Dispatching LLM function call: %s.", function_call.name)

        return fn(**function_call.args)
