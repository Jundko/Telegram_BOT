import logging
import os
import httpx
from typing import Optional

logger = logging.getLogger(__name__)


def _get_webhook() -> str:
    return os.getenv("BITRIX24_WEBHOOK", "")


def _get_responsible_id() -> int:
    return int(os.getenv("BITRIX24_RESPONSIBLE_ID", "1"))


async def _call(method: str, params: dict) -> Optional[dict]:
    webhook = _get_webhook()
    if not webhook:
        logger.warning("BITRIX24_WEBHOOK не задан — интеграция отключена.")
        return None
    url = webhook.rstrip("/") + f"/{method}.json"
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(url, json=params)
            resp.raise_for_status()
            data = resp.json()
            if "error" in data:
                logger.error("Битрикс24 вернул ошибку: %s", data)
            return data
    except Exception as exc:
        logger.error("Ошибка запроса к Битрикс24 (%s): %s", method, exc)
        return None


async def create_help_lead(
    telegram_id: int,
    username: Optional[str],
    full_name: Optional[str],
    phone: Optional[str] = None,
) -> Optional[int]:
    webhook = _get_webhook()
    responsible_id = _get_responsible_id()
    tg_link = f"https://t.me/{username}" if username else f"tg://user?id={telegram_id}"
    name_part = full_name or f"Пользователь {telegram_id}"
    phone_display = phone if phone else "не указан"

    fields = {
        "TITLE":              f"Запрос помощи от {name_part}",
        "NAME":               name_part,
        "STATUS_ID":          "NEW",
        "SOURCE_ID":          "WEB",
        "SOURCE_DESCRIPTION": "Запрос через кнопку «❗️Помощь» в Telegram-боте",
        "ASSIGNED_BY_ID":     responsible_id,
        "COMMENTS": (
            f"Пользователь запросил помощь через Telegram-бот.\n"
            f"Telegram ID: {telegram_id}\n"
            f"Ссылка: {tg_link}\n"
            f"Телефон для связи: {phone_display}"
        ),
    }

    if phone and phone != "не указан":
        fields["PHONE"] = [{"VALUE": phone, "VALUE_TYPE": "WORK"}]

    result = await _call("crm.lead.add", {"fields": fields})
    lead_id = result.get("result") if result else None

    if lead_id:
        await _call("im.notify.personal.add", {
            "USER_ID": responsible_id,
            "MESSAGE": (
                f"⚠️ Новый запрос помощи из Telegram-бота!\n"
                f"Клиент: {name_part}\n"
                f"Телефон для связи: {phone_display}\n"
                f"Ссылка на Telegram: {tg_link}\n"
                f"Лид: {webhook.split('/rest/')[0]}/crm/lead/details/{lead_id}/"
            ),
            "TYPE": "SYSTEM",
        })
        logger.info("Лид помощи создан: %s", lead_id)

    return lead_id


async def create_application_lead(
    telegram_id: int,
    username: Optional[str],
    data: dict,
) -> Optional[int]:
    responsible_id = _get_responsible_id()
    full_name = f"{data.get('name', '')} {data.get('lastname', '')}".strip()
    child_name = f"{data.get('namechildren', '')} {data.get('lastnamechildren', '')}".strip()
    tg_link = f"https://t.me/{username}" if username else f"tg://user?id={telegram_id}"

    phone = data.get("phone", "")
    if phone and not phone.startswith("+"):
        phone = "+7" + phone.lstrip("7").lstrip("8")

    fields = {
        "TITLE":          f"Заявка на занятие — {full_name}",
        "NAME":           data.get("name", ""),
        "LAST_NAME":      data.get("lastname", ""),
        "STATUS_ID":      "NEW",
        "SOURCE_ID":      "WEB",
        "ASSIGNED_BY_ID": responsible_id,
        "COMMENTS": (
            f"Заявка на занятие из Telegram-бота.\n"
            f"Родитель: {full_name}\n"
            f"Ребёнок: {child_name}\n"
            f"Телефон: {phone}\n"
            f"Email: {data.get('email', 'Не указан')}\n"
            f"Telegram ID: {telegram_id}\n"
            f"Ссылка: {tg_link}"
        ),
    }

    if phone:
        fields["PHONE"] = [{"VALUE": phone, "VALUE_TYPE": "WORK"}]

    email = data.get("email", "")
    if email and email != "Не указан":
        fields["EMAIL"] = [{"VALUE": email, "VALUE_TYPE": "WORK"}]

    result = await _call("crm.lead.add", {"fields": fields})
    lead_id = result.get("result") if result else None

    if lead_id:
        await _call("im.notify.personal.add", {
            "USER_ID": responsible_id,
            "MESSAGE": (
                f"📝 Новая заявка на занятие из Telegram-бота!\n"
                f"Родитель: {full_name}\n"
                f"Ребёнок: {child_name}\n"
                f"Телефон: {phone}\n"
                f"Ссылка: {tg_link}\n"
            ),
            "TYPE": "SYSTEM",
        })
        logger.info("Лид заявки создан: %s", lead_id)

    return lead_id