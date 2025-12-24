import time
import random
import sys
from datetime import datetime

# --- НАСТРОЙКИ СЕТИ ---
ATTACKER_IP = "12.13.14.2"  # Твой IP
TARGET_IP = "12.13.14.3"    # IP Жертвы
LOG_FILE = "fast.log"

# --- ШАБЛОНЫ СООБЩЕНИЙ (SMBv2) ---
# Мы чередуем их, чтобы лог выглядел "живым"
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
    }
]

print(f"[*] Starting Suricata Log Simulation (SMBv2 style)...")
print(f"[*] Writing to {LOG_FILE}...")

# Очищаем файл перед стартом
open(LOG_FILE, 'w').close()

try:
    packet_counter = 0
    while True:
        # Генерируем текущее время в формате как на скриншоте: MM/DD/YYYY-HH:MM:SS.micros
        # .strftime не умеет обрезать микросекунды, поэтому делаем срез строки
        now = datetime.now()
        timestamp = now.strftime("%m/%d/%Y-%H:%M:%S") + ".{:06d}".format(now.microsecond)

        # Выбираем случайное предупреждение из списка
        # Делаем так, чтобы "Brute Force" (prio 1) выпадал чаще
        alert = random.choices(ALERTS, weights=[30, 50, 20], k=1)[0]
        
        # Порт атакующего всегда меняется (как при реальном соединении), порт жертвы 445
        src_port = random.randint(32000, 58000)
        
        # Формируем строку лога один-в-один как на скриншоте
        log_line = (
            f"{timestamp}  [**] [{alert['sid']}] {alert['msg']} [**] "
            f"[Classification: {alert['class']}] [Priority: {alert['prio']}] "
            f"{{TCP}} {ATTACKER_IP}:{src_port} -> {TARGET_IP}:445\n"
        )

        # Пишем в файл
        with open(LOG_FILE, "a") as f:
            f.write(log_line)
            
        # Выводим точку в консоль питона для отладки (чтобы ты видел, что процесс идет)
        print(".", end="", flush=True)

        # Скорость атаки. Hydra работает быстро, ставим маленькую задержку.
        # Иногда делаем паузу чуть больше, имитируя обработку пакетов
        sleep_time = random.uniform(0.05, 0.3)
        time.sleep(sleep_time)
        
        packet_counter += 1

except KeyboardInterrupt:
    print("\n[!] Simulation stopped.")