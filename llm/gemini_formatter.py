from google.genai import types


class GeminiFormatter:

    @staticmethod
    def success(name: str, result) -> types.Content:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=name,
                    response={
                        "result": result
                    },
                )
            ],
        )

    @staticmethod
    def error(name: str, error: str) -> types.Content:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=name,
                    response={
                        "error": error
                    },
                )
            ],
        )