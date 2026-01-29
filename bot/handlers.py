
import json
import os
import logging
from aiogram import Router, types, F
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from bot.states import OrderStates

router = Router()

from services.rag_service import rag_service
from services.transcription_service import transcription_service

@router.message(CommandStart())
async def command_start_handler(message: Message) -> None:
    from config import config
    from aiogram.types import MenuButtonWebApp, WebAppInfo, ReplyKeyboardMarkup, KeyboardButton, WebAppInfo

    # 1. Main Menu Button (persistent)
    try:
        if config.MINI_APP_URL:
            await message.bot.set_chat_menu_button(
                chat_id=message.chat.id,
                menu_button=MenuButtonWebApp(
                    text="🛒",
                    web_app=WebAppInfo(url=config.MINI_APP_URL)
                )
            )
    except Exception as e:
        import logging
        logging.error(f"Failed to set menu button: {e}")
    
    # 2. ALSO send a Reply Keyboard button (Testing fallback)
    kb = None
    if config.MINI_APP_URL:
        kb = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="🛒 Открыть каталог", web_app=WebAppInfo(url=config.MINI_APP_URL))]],
            resize_keyboard=True
        )

    await message.answer("Привет! Открой каталог через кнопку внизу или через меню.", reply_markup=kb)

@router.message(Command("pay"))
async def cmd_pay(message: Message):
    await message.answer("Функция оплаты в разработке. 💳")

@router.message(Command("inscription"))
async def cmd_inscription(message: Message, state: FSMContext):
    await message.answer("Какую надпись вы хотите сделать на торте? Напишите текст:")
    await state.set_state(OrderStates.waiting_for_inscription)

@router.message(OrderStates.waiting_for_inscription)
async def process_inscription(message: Message, state: FSMContext):
    inscription_text = message.text
    if not inscription_text:
        await message.answer("Пожалуйста, пришлите текст.")
        return
        
    await message.answer(f"✅ Принято! Надпись на торте: «{inscription_text}»\nМы учтем это при заказе.")
    await state.clear()

@router.message(F.text, StateFilter(None))
async def echo_handler(message: Message) -> None:
    # Notify user we are thinking (optional, good UX)
    # await message.bot.send_chat_action(chat_id=message.chat.id, action="typing")
    
    response = await rag_service.query(message.text)
    await message.answer(response)

@router.message(F.voice)
async def voice_message_handler(message: Message):
    await message.bot.send_chat_action(chat_id=message.chat.id, action="typing")
    
    file_id = message.voice.file_id
    file = await message.bot.get_file(file_id)
    file_path = file.file_path
    
    # Download file locally
    temp_file_name = f"voice_{file_id}.ogg"
    await message.bot.download_file(file_path, temp_file_name)
    
    try:
        # Transcribe
        transcribed_text = await transcription_service.transcribe(temp_file_name)
        
        if not transcribed_text:
            await message.answer("Извините, не удалось распознать голосовое сообщение.")
            return

        # await message.answer(f"🎤 Вы сказали: {transcribed_text}")
        
        # Process with RAG
        response = await rag_service.query(transcribed_text)
        await message.answer(response)
        
    except Exception as e:
        await message.answer(f"Произошла ошибка при обработке: {e}")
    finally:
        # Cleanup
        if os.path.exists(temp_file_name):
            os.remove(temp_file_name)

@router.message(F.web_app_data)
async def web_app_data_handler(message: Message):
    """Handle data from Telegram Mini App"""
    logging.info(f"DEBUG: Received web_app_data: {message.web_app_data.data}")
    try:
        data = json.loads(message.web_app_data.data)
        
        if data.get('type') == 'order':
            items = data.get('items', [])
            total_price = data.get('total', 0)
            
            # Formating the message
            text_lines = ["🛒 <b>Новый заказ:</b>\n"]
            for item in items:
                name = item.get('name', 'Товар')
                qty = item.get('quantity', 1)
                price = item.get('price', 0)
                item_total = qty * price
                text_lines.append(f"▫️ {name} x{qty} — {item_total} ₽")
            
            text_lines.append(f"\n💰 <b>Итого: {total_price} ₽</b>")
            text_lines.append("\n✅ <i>Ваш заказ успешно отправлен в работу</i>")
            
            response_text = "\n".join(text_lines)
            
            await message.answer(response_text)
    except json.JSONDecodeError:
        await message.answer("Ошибка при обработке заказа. Попробуйте ещё раз.")
    except Exception as e:
        await message.answer(f"Произошла ошибка: {e}")

