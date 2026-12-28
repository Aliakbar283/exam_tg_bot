from aiogram import Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from services.db import *

dp = Dispatcher()

keyboard = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="Мои тикеты"), KeyboardButton(text="Новый тикет")]],
    resize_keyboard=True
)


class NewTicket(StatesGroup):
    text = State()


class Reply(StatesGroup):
    number = State()
    text = State()


@dp.message(CommandStart("start"))
@dp.message(F.text == "help")
async def start(message: Message, state: FSMContext):
    await message.answer(
        """Команды:\n
/start - Показать все команды
/new_ticket <тема> Создаёт новый тикет со статусом open
/my_tickets — Показывает все тикеты пользователя со статусами
/reply <ticket_id> <текст> Добавляет сообщение в переписку тикета
/ticket_history <ticket_id> Показывает всю переписку по тикету
/close_ticket <ticket_id> Закрывает тикет (статус closed)""",
        reply_markup=keyboard)


@dp.message(Command("new_ticket"))
@dp.message(F.text == "Новый тикет")
async def new_ticket_com(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(NewTicket.text)
    await message.answer("Опишите проблему")
    
@dp.message(NewTicket.text, F.text)
async def get_problem_com(message: Message, state: FSMContext):
    try:
        await add_ticket(message.from_user.id, message.text)
        await message.answer("✅ Тикет успешно создан!")
    except Exception as e:
        await message.answer("❌ Не удалось создать тикет")
    await state.clear()

@dp.message(Command("my_tickets"))
@dp.message(F.text == "Мои тикеты")
async def show_tickets_com(message: Message):
    tickets = await show_tickets(message.from_user.id)
    if not tickets:
        await message.answer("У вас нет тикетов")
    else:
        text = ""
        for ticket in tickets:
             text += f"ID: {ticket['id']}\n"
             text += f"subject: {ticket['subject']}\n"
             text += f"Статус: {ticket['status']}\n\n"
        await message.answer(text)


@dp.message(Command("reply"))
async def reply_com(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(Reply.number)
    await message.answer("Введите айди своего тикета:")

@dp.message(Reply.number, F.text)
async def get_number(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Введите корректный ID (только число)")
        return
    await state.update_data(number=int(message.text))
    await state.set_state(Reply.text)
    await message.answer("Введите сообщение:")

@dp.message(Reply.text, F.text)
async def get_text(message: Message, state: FSMContext):
    data = await state.get_data()
    number = data["number"]
    text = message.text
    
    tickets = await get_ticket(number, message.from_user.id)
    if not tickets:
        await message.answer("Тикет не найден или не принадлежит вам")
        return
    ticket = tickets[0]
    if ticket["status"] != "open":
        await message.answer("Нельзя отвечать в закрытый тикет")
        return
    try:
        await add_reply(number, text)
        await message.answer("✅ Сообщение успешно добавлено!")
    except Exception:
        await message.answer("❌ Не удалось отправить сообщение.")
    await state.clear()
        
class History(StatesGroup):
    id = State()    

@dp.message(Command("ticket_history"))
async def ticket_history_com(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(History.id)
    await message.answer("Введите ID тикета:")
    
@dp.message(History.id, F.text)
async def get_history(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Введите корректные данные:")
        return
    tick_id = int(message.text)
    tickets = await get_ticket(tick_id, message.from_user.id)
    if not tickets:
        await message.answer("Тикет не найден или он не ваш")
        return
    replies = await show_replies(tick_id)
    if not replies:
        await message.answer("История тикета пуста")
        return
    text = f"История тикета с ID {tick_id}"
    for reply in replies:
        author = "Пользователь" if reply["author"] == "user" else "Поддержка"
        text += f"{author}: \n{reply['message']}\n\n"
    await message.answer(text)
    await state.clear()

class Close(StatesGroup):
    id = State()

@dp.message(Command("close_ticket"))
async def  close_com(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(Close.id)
    await message.answer("Введите ID тикета, который хотите закрыть:")

@dp.message(Close.id, F.text)
async def close_com2(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Введите корректные данные:")
        return
    tick_id = int(message.text)
    tickets = await get_ticket(tick_id, message.from_user.id)
    if not tickets:
        await message.answer("Тикет не найден или он не ваш")
        return
    ticket = tickets[0]
    if ticket["status"] == "closed":
        await message.answer("Этот тикет уже закрыт")
        return
    try:
        await change_status(tick_id, "closed")
        await message.answer("Успешно закрыт")
    except Exception:
        await message.answer("Что то пошло не так, тикет не удалось закрыть")
    await state.clear
   
   
   
   
    
class Reopen(StatesGroup):
    id = State()


@dp.message(Command("reopen_ticket"))
async def reopen_com(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(Reopen.id)
    await message.answer("Введите ID тикета, который хотите открыть:")


@dp.message(Reopen.id, F.text)
async def process_reopen_com(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Введите корректный ID (только число)")
        return
    tick_id = int(message.text)
    tickets = await get_ticket(tick_id, message.from_user.id)
    if not tickets:
        await message.answer("Тикет не найден или он не ваш")
        await state.clear()
        return
    ticket = tickets[0]
    if ticket["status"] == "open":
        await message.answer("Этот тикет уже открыт")
        await state.clear()
        return
    try:
        await change_status(tick_id, "open")
        await message.answer("Успешно открыт")
    except Exception:
        await message.answer("Что то пошло не так, тикет не удалось открыть")
    await state.clear()
