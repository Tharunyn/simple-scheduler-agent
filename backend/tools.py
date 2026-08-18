FACULTY_SCHEDULE = {
    "Prof. Sameena": {
        "Monday": ["10:00 DBMS - Room 201", "2:00 OS - Room 203"],
        "Tuesday": ["11:00 DBMS - Room 201"],
    },
    "Prof. Kalpana": {
        "Monday": ["9:00 Computer Networks - Room 202"],
        "Wednesday": ["10:00 Computer Networks - Room 202"],
    },
}

SUBJECTS = {
    "DBMS": {"faculty": "Prof. Sameena", "room": "Room 201"},
    "OS": {"faculty": "Prof. Kalpana", "room": "Room 203"},
    "Computer Networks": {"faculty": "Prof. Kalpana", "room": "Room 202"},
}

TOOL_SCHEMAS = [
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
                        "description": "Faculty member's name",
                    },
                    "day": {
                        "type": "string",
                        "description": "Day of the week",
                    },
                },
                "required": ["faculty", "day"],
            },
        },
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
                        "description": "Subject name",
                    }
                },
                "required": ["subject"],
            },
        },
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
                        "description": "Room name",
                    },
                    "day": {
                        "type": "string",
                        "description": "Day of the week",
                    },
                },
                "required": ["room", "day"],
            },
        },
    },
]


def get_faculty_schedule(faculty: str, day: str) -> str:
    """Get a faculty member's schedule for a particular day."""
    faculty = faculty.strip().lower()
    day = day.strip().capitalize()

    for name, schedule in FACULTY_SCHEDULE.items():
        if name.lower() == faculty:
            return str(schedule.get(day, "No classes scheduled."))

    return "Faculty member not found."


def get_subject_info(subject: str) -> str:
    """Get faculty and room information for a subject."""
    subject = subject.strip().lower()

    for name, info in SUBJECTS.items():
        if name.lower() == subject:
            return str(info)

    return "Subject not found."


def get_room_schedule(room: str, day: str) -> str:
    """Get classes scheduled in a room on a particular day."""
    results = []

    for subject, info in SUBJECTS.items():
        if info["room"].lower() == room.lower():
            schedule = FACULTY_SCHEDULE.get(info["faculty"], {})
            classes = schedule.get(day.capitalize(), [])
            for class_info in classes:
                if room.lower() in class_info.lower():
                    results.append(class_info)

    return str(results) if results else "No classes found."


AVAILABLE_FUNCTIONS = {
    "get_faculty_schedule": get_faculty_schedule,
    "get_subject_info": get_subject_info,
    "get_room_schedule": get_room_schedule,
}
