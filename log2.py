import time
import random
import os
from datetime import datetime

# --- НАСТРОЙКИ ---
LOG_FILE = "/var/log/suricata/fast.log"
ATTACKER_IP = "12.13.14.2"  # Твой IP
TARGET_IP = "12.13.14.3"    # IP Жертвы (Windows)

# Убедимся, что папка для логов существует
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

# --- ШАБЛОНЫ СООБЩЕНИЙ (SMBv2) ---
# Смесь из попыток входа и брутфорса
ALERTS = [
    {
        "sid": "1:2010000:2",
        "msg": "ET POLICY SMB2 NTLM SSP Authentication Request",
        "class": "Misc activity",
        "prio": "3"
    },
    {
        "sid": "1:2001569:14",
        "msg": "ET SCAN Potential SMB2 Brute Force Attempt",
        "class": "Attempted Administrator Privilege Gain",
        "prio": "1"
    },
    {
        "sid": "1:2025641:4",
        "msg": "ET POLICY SMB2 NT Create AndX Request",
        "class": "Generic Protocol Command Decode",
        "prio": "3"
    },
    {
        "sid": "1:2001569:14",
        "msg": "ET SCAN Potential SMB2 Brute Force Attempt", 
        "class": "Attempted Administrator Privilege Gain",
        "prio": "1"
    }
]

# 1. ФАЗА ОЖИДАНИЯ (30 секунд)

# Таймер обратного отсчета для тебя (в лог не пишется, только в твою консоль)
for i in range(30, 0, -1):
    # Если хочешь полную тишину в консоли, закомментируй следующую строку
    # print(f"До старта атаки: {i} сек...", end='\r')
    time.sleep(1)



# 2. ФАЗА АТАКИ (Бесконечный цикл)
try:
    while True:
        # Генерируем timestamp (Suricata format: MM/DD/YYYY-HH:MM:SS.micros)
        now = datetime.now()
        timestamp = now.strftime("%m/%d/%Y-%H:%M:%S") + ".{:06d}".format(now.microsecond)

        # Выбираем случайное событие (Брутфорс выпадает чаще)
        alert = random.choice(ALERTS)
        
        # Рандомный порт источника (30000-60000) -> Порт 445 (SMB)
        src_port = random.randint(32000, 60000)
        
        # Формируем строку лога
        log_line = (
            f"{timestamp}  [**] [{alert['sid']}] {alert['msg']} [**] "
            f"[Classification: {alert['class']}] [Priority: {alert['prio']}] "
            f"{{TCP}} {ATTACKER_IP}:{src_port} -> {TARGET_IP}:445\n"
        )

        # ДОЗАПИСЫВАЕМ в файл (режим 'a')
        with open(LOG_FILE, "a") as f:
            f.write(log_line)
            f.flush() # Важно! Принудительно сбрасываем буфер, чтобы tail увидел сразу

        # Имитация скорости сети (быстро, но не мгновенно)
        time.sleep(random.uniform(0.05, 0.3))

except KeyboardInterrupt:
    print("\n...")