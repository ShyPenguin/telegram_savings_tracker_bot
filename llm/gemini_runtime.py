from google.genai import types

from .dispatcher import ToolDispatcher
from .gemini_formatter import GeminiFormatter

class GeminiToolRuntime:
    def __init__(self, dispatcher: ToolDispatcher):
        self.dispatcher = dispatcher

    def handle(
        self,
        function_call: types.FunctionCall
    ) -> types.Content:
        
        try:
            result = self.dispatcher.dispatch(
                function_call
            )
            print("LLM function call succeeded: %s.", function_call.name)

            return GeminiFormatter.success(
                function_call.name,
                result,
            )

        except Exception as e:
            print("LLM function call failed: %s.", function_call.name)
            return GeminiFormatter.error(
                function_call.name,
                str(e),
            )
