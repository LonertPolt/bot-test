import os
import os
import speech_recognition as sr
from pydub import AudioSegment
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes, CommandHandler
import logging

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

TOKEN = "8281204735:AAGbARJJ2kyyN8thkDCSG1gBuAObQrBYmcw"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    try:
        # Безопасный способ получить сообщение
        message = update.effective_message
        if message:
            await message.reply_text(
                "👋 Привет! Я бот для распознавания голосовых сообщений.\n\n"
                "Просто отправь мне голосовое сообщение, и я преобразую его в текст!"
            )
    except Exception as e:
        logger.error(f"Ошибка в команде /start: {e}")

async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка голосовых сообщений"""
    try:
        # Используем effective_message вместо message
        message = update.effective_message
        
        if not message or not message.voice:
            logger.warning("Нет голосового сообщения")
            return
        
        # Отправляем статус
        status_msg = await message.reply_text("⏳ Обрабатываю голосовое сообщение...")
        
        # Скачиваем файл
        voice_file = await message.voice.get_file()
        file_path = f"voice_{message.message_id}.ogg"
        await voice_file.download_to_drive(file_path)
        
        # Конвертируем в WAV
        wav_path = f"voice_{message.message_id}.wav"
        audio = AudioSegment.from_ogg(file_path)
        audio.export(wav_path, format="wav")
        
        # Распознаем речь
        recognizer = sr.Recognizer()
        with sr.AudioFile(wav_path) as source:
            audio_data = recognizer.record(source)
            
            # Пробуем распознать
            try:
                text = recognizer.recognize_google(audio_data, language="ru-RU")
                response = f"🎤 **Распознанный текст:**\n\n{text}"
            except sr.UnknownValueError:
                response = "❌ Не удалось распознать речь. Попробуйте говорить четче."
            except sr.RequestError:
                response = "❌ Ошибка сервиса распознавания"
        
        # Отправляем результат
        await status_msg.edit_text(response)
        
        # Удаляем временные файлы
        for temp_file in [file_path, wav_path]:
            if os.path.exists(temp_file):
                os.remove(temp_file)
                
    except Exception as e:
        logger.error(f"Ошибка обработки голосового: {e}")
        if 'status_msg' in locals():
            await status_msg.edit_text(f"❌ Ошибка: {str(e)}")

def main():
    """Основная функция запуска бота"""
    # Создаем Application
    application = Application.builder().token(TOKEN).build()
    
    # Добавляем обработчики
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.VOICE, handle_voice))
    
    # Запускаем бота
    print("✅ Бот запущен!")
    application.run_polling()

if __name__ == "__main__":
    main()