import re


def is_valid_russian_name(text: str) -> bool:
    """Проверяет, что строка содержит только русские буквы, пробелы и дефисы."""
    return bool(re.match(r'^[а-яА-ЯёЁ\s\-]+$', text.strip()))


def is_valid_phone(phone: str) -> tuple[bool, str]:
    """
    Проверяет номер телефона (10 цифр).
    """
    phone = phone.strip()
    if not phone.isdigit():
        return False, "❌ Пожалуйста, введите только цифры."
    if len(phone) != 10:
        return False, "❌ Номер должен содержать ровно 10 цифр.\nПример: 9123456789"
    return True, ""


def is_valid_email(email: str) -> tuple[bool, str]:
    """
    Проверяет email.
    """
    email = email.strip()
    if "@" not in email or "." not in email:
        return False, "❌ Введите корректный email.\nПример: user@example.com\n\nИли напишите «пропустить»."
    if not re.match(r'^[a-zA-Z0-9@._-]+$', email):
        return False, "❌ Email может содержать только латинские буквы, цифры и символы: @ . _ -"
    return True, ""


SKIP_WORDS = {"пропустить", "skip", "-", "нет", "не хочу"}
