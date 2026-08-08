from email import message

from aiogram import Router,
from aiogram.types import Message, CallbackQuery, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, \
    InlineKeyboardButton
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils import keyboard

from config import ADMINS
from database import save_order

router = Router()

class OrderState(StatesGroup):
    choosing_burger = State()
    entering_burger = State()

def get_main_menu():
    return ReplyKeyboardMarkup(
      keyboard=[
          [KeyboardButton(text=' Burger buyutma qilish')],
          [KeyboardButton(text='Biz haqimizda'), KeyboardButton(text="Aloqa")]
      ],
      resize_keyboard=True
    )
def get_burger_menu():
    return ReplyKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Cheeseburger - 25,000", callback_data="cheeseburger")],
            [InlineKeyboardButton(text="Double burger - 35,000", callback_data="Double burger")],
            [InlineKeyboardButton(text="Hot Burger - 30,000", callback_data="Hot Burger")]
        ]
    )

@router.message(CommandStart())
async def cmd_stars(message: Message):
    text = "Assalomu alaykum! Guliston Burger Uz tetkazib berish xizmatiga xush kelibssiz."
    await message.answer(text, reply_markup=get_main_menu())

@router.message(F.text == "Burger qilish")
async def start_order(message: Message, state: FSMContext):
    await message.answer("Marhamat, menyudan ozingizga yoqqan burgerni tanlag:", reply_markup=get_burgers_menu())
    await state.set_state(OrderState.choosing_burger)

@router.callback_query(OrderState.choosing_burger, F.data.startswith("/burger"))
async def process_burger(callback: CallbackQuery, state: FSMContext):
    burger_name = callback.data.split("_"[1].capitalize()
    await state.update_data(burger=burger_name)
    await callback.message.answer("Raqamingizni yuboring (masalan: +998908767669 yoki tugmani bosing):",
                                  reply_markup=ReplyKeyboardMarkup(
                                      keyboard=[
                                          [KeyboardButton(text="Telefon raqamni yuborish", request_contact=True)]],
                                        resize_keyboard=True,
                                        one_time_keyboard=True,
                                  ))
    await state.set_state(OrderState.entering_phone)
    await callback.answer()


@router.message(OrderState.entering_phone, F.contact | F.text)
async def process_phone(massage: Message, state: FSMContext):
        phone = message.contact.phone_number if message.contact else massage.text
        data = await state.get_data()
        burger = data.get('burger')

        save_order(message.from_user.id, message.from_user.full_name, phone, burger)

        await massage.amswer(
            f"Buyutmangiz qabul qilindi!\nBurger: {burger}\ntez orada operatorimiz sz bilan boglanishadi.",
            reply_markup=get_main_menu())


