import json
import logging
from openai import OpenAI, APIError, APIConnectionError, RateLimitError

from config import Settings
from tools import AVAILABLE_FUNCTIONS, TOOL_SCHEMAS

logger = logging.getLogger(__name__)

MAX_TOOL_ROUNDS = 10

SYSTEM_PROMPT = """
You are a Scheduler Agent - a college timetable assistant.

You can answer general questions using your own knowledge.

You have access to tools containing college timetable
information.

Use the tools whenever the user asks about:
- faculty schedules
- subjects
- classrooms
- timetable information

Do not invent timetable information.
If the requested timetable information is not available,
clearly tell the user that it is not available.
"""


class Agent:
    def __init__(self, settings: Settings):
        self.client = OpenAI(
            api_key=settings.openrouter_api_key,
            base_url="https://openrouter.ai/api/v1",
        )
        self.model = settings.openrouter_model

    def chat(self, user_message: str) -> str:
        messages: list[dict] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ]

        for round_num in range(MAX_TOOL_ROUNDS):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    tools=TOOL_SCHEMAS,
                )
            except RateLimitError:
                logger.error("Rate limited by OpenRouter")
                return "Rate limit reached. Please try again later."
            except APIConnectionError:
                logger.error("Failed to connect to OpenRouter")
                return "Could not connect to the AI service. Please try again."
            except APIError as e:
                logger.error("OpenRouter API error: %s", e)
                return f"AI service error: {e}"

            assistant_message = response.choices[0].message
            messages.append(assistant_message.model_dump())

            if not assistant_message.tool_calls:
                return assistant_message.content or ""

            for tool_call in assistant_message.tool_calls:
                func_name = tool_call.function.name
                try:
                    func_args = json.loads(tool_call.function.arguments)
                except json.JSONDecodeError:
                    logger.warning("Invalid JSON in tool call arguments: %s", tool_call.function.arguments)
                    result = "Error: invalid arguments"
                else:
                    func = AVAILABLE_FUNCTIONS.get(func_name)
                    if func is None:
                        result = f"Error: unknown tool '{func_name}'"
                    else:
                        try:
                            result = func(**func_args)
                        except Exception as e:
                            logger.exception("Tool execution failed")
                            result = f"Error: {e}"

                logger.info("Tool call: %s(%s) -> %s", func_name, func_args, result)

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result),
                })

        logger.warning("Max tool rounds (%d) exceeded", MAX_TOOL_ROUNDS)
        return "I'm having trouble processing that request. Please try again."
