from aiogram import Bot, Dispatcher
from aiogram import types
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
import asyncio




region_buttons = [[InlineKeyboardButton(text="Екатеринбург",callback_data="EKB")],
                  [InlineKeyboardButton(text="Москва",callback_data="MSK")],
                  [InlineKeyboardButton(text="Санкт-Петербург",callback_data="SPB")],
                  [InlineKeyboardButton(text="Любой",callback_data="ANYREG")]]
region_kb = InlineKeyboardMarkup(inline_keyboard=region_buttons)
region_cb_data = ["EKB","MSK","SPB","ANYREG"]



car_brands = [
    "Audi", "BMW", "Changan", "Chery", "Chevrolet", "Daewoo", "Ford",
    "Geely", "HAVAL", "Honda", "Hyundai", "Kia", "Lexus", "Mazda",
    "Mercedes-Benz", "Mitsubishi", "Nissan", "Opel", "Peugeot", "Renault", "Skoda",
    "Subaru", "TENET", "Toyota", "Volkswagen", "ВАЗ (LADA)", "ГАЗ", "УАЗ"
]

brand_buttons = [[InlineKeyboardButton(text=i,callback_data=i)] for i in car_brands]

brand_kb = InlineKeyboardMarkup(inline_keyboard=brand_buttons)

model_buttons = {
    "LADA": [[InlineKeyboardButton(text="2110",callback_data="2110")],
             [InlineKeyboardButton(text="2114",callback_data="2114")],
             [InlineKeyboardButton(text="Kalina",callback_data="Kalina")]],
    "Mercedez-Benz": [[InlineKeyboardButton(text="w220",callback_data="w220")],
                       [InlineKeyboardButton(text="w210",callback_data="w210")]],
    "BMW": [[InlineKeyboardButton(text="x5",callback_data="x5")],
            [InlineKeyboardButton(text="m5",callback_data="m5")]]
}
model_cb_data = {

}
more_param_buttons = [
    [InlineKeyboardButton(text="Пробег",callback_data="Probeg")],
    [InlineKeyboardButton(text="Минимальный год выпуска",callback_data="year")],
    [InlineKeyboardButton(text="Минимальная цена",callback_data="min_price")],
    [InlineKeyboardButton(text="Максимальная цена",callback_data="max_price")],
    [InlineKeyboardButton(text="Нинада",callback_data="None")]
]

class SearchStates(StatesGroup):
    waiting_for_radius = State()
    waiting_for_model = State()
    waiting_for_brand = State()
    waiting_for_min_price = State()
    waiting_for_max_price = State()
    waiting_for_more_param = State()
    waiting_for_probeg = State()
    waiting_for_year = State()


async def main():
    bot = Bot(token=TOKEN)
    dp = Dispatcher()

    # Хендлер команды /start
    @dp.message(Command("start"))
    async def start_handler(message: types.Message):
        await message.answer("Привет! Я бот который поможет тебе двигаться на перекупстве.\n"
                             "Для поиска объявлений напиши объявление")

    @dp.message(lambda m: m.text and m.text.lower() == "объявление")
    async def menu_handler(message: types.Message):
        await message.answer("Выбери регион:", reply_markup=region_kb)

    @dp.message(SearchStates.waiting_for_radius)
    async def radius_handler(message: Message, state: FSMContext):
        try:
            radius = int(message.text)  # конвертируем в число
        except ValueError:
            await message.answer("Нужно ввести число, попробуй ещё раз:")
            return
        await state.update_data(radius=radius)
        await message.answer("Выбери марку", reply_markup=brand_kb)
        await state.set_state(SearchStates.waiting_for_brand)


    @dp.callback_query(SearchStates.waiting_for_brand)
    async def brand_handler(call: CallbackQuery, state: FSMContext):
        await state.update_data(brand=call.data)
        await call.message.answer("Выбери модель", reply_markup=InlineKeyboardMarkup(inline_keyboard=model_buttons[call.data]))
        await state.set_state(SearchStates.waiting_for_model)
        await call.answer()

    @dp.callback_query(SearchStates.waiting_for_model)
    async def model_handler(call:CallbackQuery,state:FSMContext):
        #добавить дату колбеков добавить if но пока что вломняк
        await state.update_data(model=call.data)
        await call.message.answer("Выбери еще параметры",reply_markup=InlineKeyboardMarkup(inline_keyboard=more_param_buttons))
        await state.set_state(SearchStates.waiting_for_more_param)
        await call.answer()

    @dp.callback_query(SearchStates.waiting_for_more_param)
    async def more_param_handler(call: CallbackQuery, state: FSMContext):
        if call.data == "Probeg":
            await call.message.answer("Введи максимальный пробег")
            await state.set_state(SearchStates.waiting_for_probeg)
        if call.data == "year":
            await call.message.answer("Введи минимальный год выпуска")
            await state.set_state(SearchStates.waiting_for_year)
        if call.data == "min_price":
            await call.message.answer("Введи минимальную цену")
            await state.set_state(SearchStates.waiting_for_min_price)
        if call.data == "max_price":
            await call.message.answer("Введи максимальную цену")
            await state.set_state(SearchStates.waiting_for_max_price)
        if call.data == "None":
            data = await state.get_data()
            data_str = "\n".join([f"{key}: {value}" for key, value in data.items()])
            await call.message.answer(f"Данные пользователя:\n{data_str}")
        await call.answer()


    @dp.message(SearchStates.waiting_for_min_price)
    async def min_price_handler(message: Message, state: FSMContext):
        try:
            min_price = int(message.text)  # конвертируем в число
        except ValueError:
            await message.answer("Нужно ввести число, попробуй ещё раз:")
            return
        await state.update_data(min_price=min_price)
        await message.answer("Выбери еще параметры",
                                  reply_markup=InlineKeyboardMarkup(inline_keyboard=more_param_buttons))
        await state.set_state(SearchStates.waiting_for_more_param)

    @dp.message(SearchStates.waiting_for_max_price)
    async def max_price_handler(message: Message, state: FSMContext):
        try:
            max_price = int(message.text)  # конвертируем в число
        except ValueError:
            await message.answer("Нужно ввести число, попробуй ещё раз:")
            return
        await state.update_data(max_price=max_price)
        await message.answer("Выбери еще параметры",
                                  reply_markup=InlineKeyboardMarkup(inline_keyboard=more_param_buttons))
        await state.set_state(SearchStates.waiting_for_more_param)

    @dp.message(SearchStates.waiting_for_probeg)
    async def probeg_handler(message: Message, state: FSMContext):
        try:
            probeg = int(message.text)  # конвертируем в число
        except ValueError:
            await message.answer("Нужно ввести число, попробуй ещё раз:")
            return
        await state.update_data(probeg=probeg)
        await message.answer("Выбери еще параметры",
                             reply_markup=InlineKeyboardMarkup(inline_keyboard=more_param_buttons))
        await state.set_state(SearchStates.waiting_for_more_param)

    @dp.message(SearchStates.waiting_for_year)
    async def year_handler(message: Message, state: FSMContext):
        try:
            year = int(message.text)  # конвертируем в число
        except ValueError:
            await message.answer("Нужно ввести число, попробуй ещё раз:")
            return
        await state.update_data(year=year)
        await message.answer("Выбери еще параметры",
                             reply_markup=InlineKeyboardMarkup(inline_keyboard=more_param_buttons))
        await state.set_state(SearchStates.waiting_for_more_param)

    @dp.callback_query()
    async def callback_handler(call: CallbackQuery,state: FSMContext):
        if call.data in region_cb_data:
            await call.message.answer(f"Введи радиус поиска в километрах")
            await state.set_state(SearchStates.waiting_for_radius)
            await state.update_data(region=call.data)  # сохраняем выбранный регион
        await call.answer()

    # Хендлер любого текстового сообщения
    @dp.message()
    async def message_handler(message: types.Message):
        text = message.text
        await message.answer(f"Я получил: {text}")

    await dp.start_polling(bot)
asyncio.run(main())