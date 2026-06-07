from aiogram.fsm.state import State, StatesGroup


class Form(StatesGroup):
    # Согласие на обработку персональных данных
    consent          = State()

    # Поля заявки
    name             = State()
    lastname         = State()
    namechildren     = State()
    lastnamechildren = State()
    phone            = State()
    email            = State()

    # Состояния когда заявки уже есть
    existing         = State()   
    choose_edit      = State()   
    choose_delete    = State()   

    # Состояние помощи
    help_confirm     = State()   
    help_phone       = State()   
    waiting_operator = State()   
    