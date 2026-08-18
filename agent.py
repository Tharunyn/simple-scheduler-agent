from openai import OpenAI
import os
import json
from dotenv import load_dotenv

load_dotenv()


# ============================================================
# OPENROUTER CLIENT
# ============================================================

client = OpenAI(
    api_key=os.environ["OPENROUTER_API_KEY"],
    base_url="https://openrouter.ai/api/v1"
)


# ============================================================
# TIMETABLE DATA
# ============================================================

faculty_schedule = {
    "Prof. Sameena": {
        "Monday": [
            "10:00 DBMS - Room 201",
            "2:00 OS - Room 203"
        ],
        "Tuesday": [
            "11:00 DBMS - Room 201"
        ]
    },

    "Prof. Kalpana": {
        "Monday": [
            "9:00 Computer Networks - Room 202"
        ],
        "Wednesday": [
            "10:00 Computer Networks - Room 202"
        ]
    }
}


subjects = {
    "DBMS": {
        "faculty": "Prof. Sameena",
        "room": "Room 201"
    },

    "OS": {
        "faculty": "Prof. Kalpana",
        "room": "Room 203"
    },

    "Computer Networks": {
        "faculty": "Prof. Kalpana",
        "room": "Room 202"
    }
}


# ============================================================
# TOOLS
# ============================================================

def get_faculty_schedule(faculty: str, day: str):
    """Get a faculty member's schedule for a particular day."""

    faculty = faculty.strip().lower()
    day = day.strip().capitalize()

    for faculty_name, schedule in faculty_schedule.items():

        if faculty_name.lower() == faculty:
            return schedule.get(
                day,
                "No classes scheduled."
            )

    return "Faculty member not found."


def get_subject_info(subject: str):
    """Get faculty and room information for a subject."""

    subject = subject.strip().lower()

    for subject_name, info in subjects.items():

        if subject_name.lower() == subject:
            return info

    return "Subject not found."


def get_room_schedule(room: str, day: str):
    """Get classes scheduled in a room on a particular day."""

    results = []

    for subject, info in subjects.items():

        if info["room"].lower() == room.lower():

            faculty = info["faculty"]

            schedule = faculty_schedule.get(
                faculty,
                {}
            )

            classes = schedule.get(
                day.capitalize(),
                []
            )

            for class_info in classes:

                if room.lower() in class_info.lower():
                    results.append(class_info)

    if results:
        return results

    return "No classes found."


# ============================================================
# AGENT
# ============================================================

MODEL = os.environ["OPENROUTER_MODEL"]

SYSTEM_PROMPT = """
You are a college timetable assistant.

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

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_faculty_schedule",
            "description": "Get a faculty member's schedule for a particular day.",
            "parameters": {
                "type": "object",
                "properties": {
                    "faculty": {
                        "type": "string",
                        "description": "Faculty member's name"
                    },
                    "day": {
                        "type": "string",
                        "description": "Day of the week"
                    }
                },
                "required": ["faculty", "day"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_subject_info",
            "description": "Get faculty and room information for a subject.",
            "parameters": {
                "type": "object",
                "properties": {
                    "subject": {
                        "type": "string",
                        "description": "Subject name"
                    }
                },
                "required": ["subject"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_room_schedule",
            "description": "Get classes scheduled in a room on a particular day.",
            "parameters": {
                "type": "object",
                "properties": {
                    "room": {
                        "type": "string",
                        "description": "Room name"
                    },
                    "day": {
                        "type": "string",
                        "description": "Day of the week"
                    }
                },
                "required": ["room", "day"]
            }
        }
    }
]

AVAILABLE_FUNCTIONS = {
    "get_faculty_schedule": get_faculty_schedule,
    "get_subject_info": get_subject_info,
    "get_room_schedule": get_room_schedule,
}


def run_agent():
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    while True:
        user_input = input("\nYou: ")

        if user_input.lower() == "exit":
            print("Agent: Goodbye!")
            break

        messages.append({"role": "user", "content": user_input})

        while True:
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=TOOLS,
            )

            assistant_message = response.choices[0].message
            messages.append(assistant_message)

            if not assistant_message.tool_calls:
                print("\nAgent:", assistant_message.content)
                break

            for tool_call in assistant_message.tool_calls:
                func_name = tool_call.function.name
                func_args = json.loads(tool_call.function.arguments)
                func = AVAILABLE_FUNCTIONS[func_name]
                result = func(**func_args)

                print(f"  [Tool: {func_name} -> {result}]")

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result),
                })


run_agent()