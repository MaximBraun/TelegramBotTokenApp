from typing import Iterable

from app.constants import LIMITS


def split_text(
    header: str, items: Iterable[str], max_len: int = LIMITS.TELEGRAM_SAFE_LEN
) -> list[str]:
    parts: list[str] = []
    current = header
    for item in items:
        if len(current) + len(item) + 2 > max_len:
            parts.append(current)
            current = header + item
        else:
            current += item
    if current:
        parts.append(current)
    return parts


def format_app_item(name: str, application_id: str, available_tokens: int) -> str:
    status = "✅ Включены" if available_tokens > 0 else "❌ Отключены"
    return (
        f"• {name}\n"
        f"  ID: <code>{application_id}</code>\n"
        f"  Токены: {status} ({available_tokens})\n\n"
    )
