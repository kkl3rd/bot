import os
from dotenv import load_dotenv

# Загружаем переменные из .env
load_dotenv()

# Настройки бота
BOT_TOKEN = os.getenv('BOT_TOKEN')
ADMIN_ID = int(os.getenv('ADMIN_ID'))

# Настройки PasarGuard
PASARGUARD_URL = os.getenv('PASARGUARD_URL')
PASARGUARD_USERNAME = os.getenv('PASARGUARD_USERNAME')
PASARGUARD_PASSWORD = os.getenv('PASARGUARD_PASSWORD')

# Настройки оплаты
PAYMENT_PHONE = os.getenv('PAYMENT_PHONE')
PAYMENT_BANK_BIC = os.getenv('PAYMENT_BANK_BIC')
PAYMENT_BANK_NAME = os.getenv('PAYMENT_BANK_NAME')
SUBSCRIPTION_PRICE = 100  # рублей
SUBSCRIPTION_DAYS = 30  # дней

# База данных
DATABASE_PATH = 'vpn_bot.db'
