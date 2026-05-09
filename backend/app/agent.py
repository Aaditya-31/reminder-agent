import json
import os
from collections.abc import Callable
from typing import Any

from openai import OpenAI

from .models import Appointment, Visit


def _patient_history_tool(visits: list[Visit]) -> dict[str, Any]:
    total_visits = len(visits)
    no_shows = sum(1 for v in visits if v.status == "no_show")
    completed = sum(1 for v in visits if v.status == "completed")
    no_show_rate = round(no_shows / total_visits, 2) if total_visits > 0 else 0.0
    return {
        "total_visits": total_visits,
        "completed_visits": completed,
        "no_shows": no_shows,
        "no_show_rate": no_show_rate,
    }


def _heuristic_fallback(appointment: Appointment, history: dict[str, Any]) -> tuple[str, str]:
    high_risk = history["no_show_rate"] >= 0.4 or appointment.appointment_type.lower() in {
        "procedure",
        "post-op",
    }
    if appointment.patient.age >= 65 or high_risk:
        channel = "phone_call"
    elif appointment.appointment_type.lower() in {"annual checkup", "follow-up"}:
        channel = "sms"
    else:
        channel = "email"

    msg = (
        f"Hello {appointment.patient.full_name}, this is a reminder for your "
        f"{appointment.appointment_type} appointment on {appointment.scheduled_for.strftime('%Y-%m-%d %H:%M')}. "
        "Reply or call us if you need to reschedule."
    )
    return channel, msg


def decide_channel_and_message(
    appointment: Appointment,
    history_fetcher: Callable[[int], list[Visit]],
) -> tuple[str, str]:
    visits = history_fetcher(appointment.patient_id)
    history = _patient_history_tool(visits)

    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    if not api_key:
        return _heuristic_fallback(appointment, history)

    client = OpenAI(api_key=api_key)
    tools = [
        {
            "type": "function",
            "function": {
                "name": "get_patient_history",
                "description": "Fetch summary of patient's visit history",
                "parameters": {
                    "type": "object",
                    "properties": {"patient_id": {"type": "integer"}},
                    "required": ["patient_id"],
                    "additionalProperties": False,
                },
            },
        }
    ]

    system_prompt = (
        "You are a clinical operations assistant. Choose one reminder channel: sms, email, or phone_call. "
        "Use tool calling to fetch patient history before deciding. Return strict JSON with keys "
        "channel and message."
    )
    user_prompt = (
        f"Patient id: {appointment.patient_id}\n"
        f"Patient name: {appointment.patient.full_name}\n"
        f"Patient age: {appointment.patient.age}\n"
        f"Appointment type: {appointment.appointment_type}\n"
        f"Scheduled for: {appointment.scheduled_for.isoformat()}\n"
        "Decide channel and draft reminder."
    )

    first = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        tools=tools,
        tool_choice="auto",
    )

    msg = first.choices[0].message
    if not msg.tool_calls:
        return _heuristic_fallback(appointment, history)

    tool_call = msg.tool_calls[0]
    args = json.loads(tool_call.function.arguments or "{}")
    requested_patient_id = int(args.get("patient_id", appointment.patient_id))
    tool_result = _patient_history_tool(history_fetcher(requested_patient_id))

    second = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
            msg,
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": "get_patient_history",
                "content": json.dumps(tool_result),
            },
        ],
        response_format={"type": "json_object"},
    )

    payload = json.loads(second.choices[0].message.content or "{}")
    channel = payload.get("channel", "sms")
    message = payload.get(
        "message",
        f"Reminder: {appointment.appointment_type} on {appointment.scheduled_for.strftime('%Y-%m-%d %H:%M')}.",
    )
    if channel not in {"sms", "email", "phone_call"}:
        channel = "sms"
    return channel, message
