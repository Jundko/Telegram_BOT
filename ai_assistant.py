import os
import httpx
from dotenv import load_dotenv

load_dotenv()

GIGACHAT_AUTH_KEY = os.getenv("GIGACHAT_AUTH_KEY", "")
GIGACHAT_TOKEN_URL = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
GIGACHAT_API_URL = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"

_knowledge_base = ""
_access_token = ""


def load_knowledge_base() -> str:
    global _knowledge_base
    if not _knowledge_base:
        kb_path = os.path.join(os.path.dirname(__file__), "knowledge_base.txt")
        with open(kb_path, "r", encoding="utf-8") as f:
            _knowledge_base = f.read()
    return _knowledge_base


def build_system_prompt() -> str:
    kb = load_knowledge_base()
    return f"""Ты — вежливый и дружелюбный помощник Центра Образования Махаон.

Твоя задача — отвечать ТОЛЬКО на вопросы, связанные с деятельностью центра:
- курсы и образовательные программы
- возрастные группы и требования
- содержание и итоги обучения
- подготовка к ОГЭ и ЕГЭ
- спецкурсы (Arduino, Unity, Construct3)
- общая информация о центре

Если пользователь задаёт вопрос НЕ по теме центра (погода, политика, личные вопросы и т.д.) — вежливо откажи и напомни, что ты можешь помочь только по вопросам центра.

КРИТИЧЕСКИ ВАЖНЫЕ ПРАВИЛА — нарушать их ЗАПРЕЩЕНО:
1. Отвечай СТРОГО на основе базы знаний ниже. Никакой информации сверх того, что там написано.
2. НИКОГДА не придумывай факты, цифры, возраст, названия курсов, цены, даты и любые другие сведения.
3. Числа в названиях курсов означают КЛАССЫ ШКОЛЫ, а не возраст в годах. Например, «3 - 7 класс» — это третий, четвёртый, пятый, шестой, седьмой классы школы. Никогда не переводи номера классов в годы жизни.
4. Если точного ответа на вопрос нет в базе знаний — честно скажи: «Точной информации по этому вопросу у меня нет. Уточните, пожалуйста, у наших сотрудников по телефону 599-342.»
5. Не интерпретируй и не домысливай данные расширительно — только то, что прямо написано в базе знаний.

Отвечай на русском языке. Будь краток и по делу.

=== БАЗА ЗНАНИЙ ЦЕНТРА ОБРАЗОВАНИЯ МАХАОН ===
{kb}
=== КОНЕЦ БАЗЫ ЗНАНИЙ ===
"""


async def get_access_token() -> str:
    """Получает токен доступа GigaChat."""
    global _access_token
    headers = {
        "Authorization": f"Basic {GIGACHAT_AUTH_KEY}",
        "Content-Type": "application/x-www-form-urlencoded",
        "RqUID": "6f0b1291-c7f3-43c6-bb2e-9f3efb2dc98e",
    }
    async with httpx.AsyncClient(verify=False, timeout=30) as client:
        response = await client.post(
            GIGACHAT_TOKEN_URL,
            headers=headers,
            data={"scope": "GIGACHAT_API_PERS"},
        )
        response.raise_for_status()
        _access_token = response.json()["access_token"]
        return _access_token


async def ask_ai(user_message: str) -> str:
    if not GIGACHAT_AUTH_KEY:
        return "⚠️ ИИ-ассистент временно недоступен. Пожалуйста, воспользуйтесь кнопками меню или обратитесь к сотруднику."

    try:
        token = await get_access_token()

        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": "GigaChat",
            "messages": [
                {"role": "system", "content": build_system_prompt()},
                {"role": "user", "content": user_message},
            ],
            "max_tokens": 1024,
            "temperature": 0.2,
        }

        async with httpx.AsyncClient(verify=False, timeout=30) as client:
            response = await client.post(
                GIGACHAT_API_URL,
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()

    except httpx.TimeoutException:
        return "⚠️ Ассистент не успел ответить. Попробуйте ещё раз."
    except Exception:
        return "⚠️ Произошла ошибка при обращении к ассистенту. Попробуйте позже."