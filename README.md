# LED Dimmer Controller - Документация кода

## 🏗️ Архитектура и структура

### **Основной класс LEDDimmerApp**
```python
class LEDDimmerApp:
    def __init__(self, root):
        # Цветовая схема интерфейса
        self.colors = {
            'bg': '#1a1a2e',          # Основной фон
            'fg': '#e6e6e6',          # Цвет текста
            'accent': '#0f4c75',      # Акцентный цвет
            'secondary': '#16213e',   # Вторичный фон
            'success': '#4CAF50',     # Цвет успеха
            'danger': '#f44336',      # Цвет ошибки/выключения
            'warning': '#ff9800',     # Цвет предупреждения
            'info': '#2196F3'         # Информационный цвет
        }
        
        # Переменные состояния
        self.start_time_var = tk.StringVar(value="18:00")
        self.end_time_var = tk.StringVar(value="06:00")
        self.is_running = False       # Флаг работы планировщика
        self.led_status = False       # Статус фонарика
        self.scheduler_thread = None  # Поток планировщика
```

## 🎨 Графический интерфейс

### **Централизованное создание стилей**
```python
# Все визуальные элементы используют единую цветовую схему
header_frame = tk.Frame(self.root, bg=self.colors['accent'], height=100)

# Карточный дизайн для организации контента
time_card = tk.Frame(main_container, bg=self.colors['secondary'])

# Интерактивные элементы с ховер-эффектами
self.start_button = tk.Button(
    button_container,
    text="▶ ЗАПУСТИТЬ АВТОМАТИЧЕСКИЙ РЕЖИМ",
    command=self.start_scheduler,
    bg=self.colors['success'],
    fg="white",
    activebackground="#45a049",  # Цвет при наведении
    cursor="hand2"               # Курсор-указатель
)
```

### **Система карточек (Card-based layout)**
```python
# Каждая секция оформлена как карточка
def create_card(parent, title, content_widgets):
    """Шаблон для создания карточки"""
    card = tk.Frame(parent, bg=self.colors['secondary'])
    header = tk.Frame(card, bg=self.colors['accent'], height=40)
    # ... заполнение содержимого
```

## ⚙️ Ядро функциональности

### **Валидация и парсинг времени**
```python
def validate_time_format(self, time_str):
    """Проверка корректности формата времени ЧЧ:ММ"""
    try:
        datetime.strptime(time_str, "%H:%M")
        return True
    except ValueError:
        return False

def parse_time(self, time_str):
    """Преобразование строки в объект time"""
    return datetime.strptime(time_str, "%H:%M").time()
```

### **Логика временных интервалов**
```python
def is_time_between(self, check_time, start_time, end_time):
    """
    Проверяет, находится ли check_time между start_time и end_time
    Корректно обрабатывает интервалы через полночь
    """
    if start_time < end_time:
        # Нормальный интервал: 08:00 - 20:00
        return start_time <= check_time < end_time
    else:
        # Интервал через полночь: 22:00 - 06:00
        return check_time >= start_time or check_time < end_time
```

## 🔄 Система управления

### **Ядро планировщика**
```python
def run_scheduler(self):
    """
    Фоновый поток планировщика.
    Проверяет время каждую минуту и выполняет действия по расписанию
    """
    last_check_minute = -1  # Трекер для проверки раз в минуту
    
    while self.is_running:
        try:
            current_time = datetime.now()
            
            # Оптимизация: проверяем только при смене минуты
            if current_time.minute != last_check_minute:
                last_check_minute = current_time.minute
                
                current_str = current_time.strftime("%H:%M")
                current_time_only = current_time.time()
                
                # 1. Проверка точного совпадения времени
                if current_str == self.start_time_var.get():
                    self.turn_on_led()
                elif current_str == self.end_time_var.get():
                    self.turn_off_led()
                
                # 2. Проверка попадания в интервал (на случай пропуска точного времени)
                start_time = self.parse_time(self.start_time_var.get())
                end_time = self.parse_time(self.end_time_var.get())
                should_be_on = self.is_time_between(current_time_only, start_time, end_time)
                
                # 3. Коррекция состояния при необходимости
                if should_be_on and not self.led_status:
                    self.turn_on_led()
                elif not should_be_on and self.led_status:
                    self.turn_off_led()
            
            time_module.sleep(1)  # Не нагружаем CPU
            
        except Exception as e:
            self.log_message(f"⚠️ Ошибка в планировщике: {str(e)}")
            time_module.sleep(5)
```

### **Менеджер состояния**
```python
def update_status_indicator(self):
    """Обновление визуальных индикаторов состояния"""
    if self.led_status:
        # Фонарик включен
        self.status_indicator.config(
            text="ВКЛЮЧЕН", 
            bg=self.colors['success'], 
            fg="white"
        )
    else:
        # Фонарик выключен
        self.status_indicator.config(
            text="ВЫКЛЮЧЕН", 
            bg=self.colors['danger'], 
            fg="white"
        )
```

## 📝 Система логирования

### **Умное логирование с цветовым кодированием**
```python
def log_message(self, message):
    """
    Добавляет сообщение в лог с временной меткой
    Автоматически определяет тип сообщения для цветового оформления
    """
    timestamp = datetime.now().strftime("%H:%M:%S")
    formatted_message = f"[{timestamp}] {message}"
    
    self.log_text.config(state="normal")
    
    # Цветовое кодирование по содержанию сообщения
    if "ВКЛЮЧЕН" in message.upper():
        self.log_text.insert("end", formatted_message + "\n", "success")
    elif "ВЫКЛЮЧЕН" in message.upper():
        self.log_text.insert("end", formatted_message + "\n", "danger")
    elif "ОШИБКА" in message.upper():
        self.log_text.insert("end", formatted_message + "\n", "warning")
    elif "ЗАПУЩЕН" in message.upper():
        self.log_text.insert("end", formatted_message + "\n", "info")
    else:
        self.log_text.insert("end", formatted_message + "\n")
    
    self.log_text.see("end")  # Автопрокрутка к последнему сообщению
    self.log_text.config(state="disabled")
```

## 🚀 Запуск и управление

### **Инициализация и запуск планировщика**
```python
def start_scheduler(self):
    """
    Запуск автоматического режима с валидацией и настройкой
    """
    # 1. Валидация входных данных
    if not self.validate_time_format(self.start_time_var.get()):
        messagebox.showerror("Ошибка", "Неверный формат времени начала!")
        return
    
    # 2. Проверка на дублирование времени
    if self.start_time_var.get() == self.end_time_var.get():
        messagebox.showerror("Ошибка", "Время включения и выключения не могут совпадать!")
        return
    
    # 3. Установка начального состояния
    current_time = datetime.now().time()
    start_time = self.parse_time(self.start_time_var.get())
    end_time = self.parse_time(self.end_time_var.get())
    
    if self.is_time_between(current_time, start_time, end_time):
        self.turn_on_led()
        self.log_message("🔍 Текущее время соответствует периоду работы")
    else:
        self.turn_off_led()
        self.log_message("🔍 Текущее время НЕ соответствует периоду работы")
    
    # 4. Запуск фонового потока
    self.is_running = True
    self.scheduler_thread = threading.Thread(target=self.run_scheduler, daemon=True)
    self.scheduler_thread.start()
    
    # 5. Обновление интерфейса
    self.start_button.config(state="disabled", bg="#95a5a6")
    self.stop_button.config(state="normal", bg=self.colors['danger'])
    self.scheduler_indicator.config(text="РАБОТАЕТ", bg=self.colors['success'])
```

<img width="542" height="683" alt="image" src="https://github.com/user-attachments/assets/e6fecc93-16cf-4151-9e14-78fe6df2cb6a" />

### **Безопасная остановка**
```python
def stop_scheduler(self):
    """
    Корректная остановка планировщика с освобождением ресурсов
    """
    if not self.is_running:
        return
    
    # 1. Остановка фонового потока
    self.is_running = False
    
    # 2. Сброс состояния фонарика
    self.turn_off_led()
    
    # 3. Восстановление интерфейса
    self.start_button.config(state="normal", bg=self.colors['success'])
    self.stop_button.config(state="disabled", bg="#95a5a6")
    self.scheduler_indicator.config(text="ОСТАНОВЛЕН", bg=self.colors['danger'])
    
    self.log_message("🛑 АВТОМАТИЧЕСКИЙ РЕЖИМ ОСТАНОВЛЕН")
```

## 🔌 Точки расширения

### **Абстракция управления устройством**
```python
def turn_on_led(self):
    """
    Точка расширения для управления реальным оборудованием.
    В текущей реализации - имитация работы.
    """
    if not self.led_status:
        self.led_status = True
        self.update_status_indicator()
        self.log_message("✅ ФОНАРИК ВКЛЮЧЕН")
        
        # === ЗДЕСЬ ДОБАВЛЯЕТСЯ КОД ДЛЯ РЕАЛЬНОГО УСТРОЙСТВА ===
        # Пример для Raspberry Pi GPIO:
        # GPIO.output(LED_PIN, GPIO.HIGH)
        
        # Пример для Arduino через Serial:
        # self.ser.write(b'1')
        
        # Пример для WiFi устройства:
        # requests.get(f"http://{device_ip}/led/on")

def turn_off_led(self):
    """Аналогичная точка расширения для выключения"""
    if self.led_status:
        self.led_status = False
        self.update_status_indicator()
        self.log_message("🔴 ФОНАРИК ВЫКЛЮЧЕН")
```

## 🎯 Ключевые особенности реализации

### **Оптимизация производительности**
- Проверка времени только при смене минуты
- Использование `daemon=True` для фоновых потоков
- Минимальная загрузка CPU в основном цикле (`sleep(1)`)

### **Обработка граничных случаев**
- Корректная работа с интервалами через полночь
- Защита от ввода некорректного времени
- Обработка исключений в фоновом потоке
- Подтверждение выхода при работающем планировщике

### **Модульность архитектуры**
- Четкое разделение GUI и бизнес-логики
- Возможность замены компонентов управления
- Легкое добавление новых функций
- Поддержка различных платформ оборудования

## 💡 Принципы проектирования

1. **Принцип единой ответственности** - каждый метод выполняет одну четкую задачу
2. **Открытость/закрытость** - система легко расширяется без модификации основного кода
3. **Инверсия зависимостей** - высокоуровневые модули не зависят от низкоуровневых реализаций
4. **Изоляция состояния** - четкое разделение состояния GUI и бизнес-логики
