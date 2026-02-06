import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, time
import threading
import time as time_module
import sys

class LEDDimmerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("LED Dimmer - Управление фонариком")
        self.root.geometry("550x700")
        self.root.resizable(False, False)
        
        # Настройка цветовой схемы
        self.colors = {
            'bg': '#1a1a2e',
            'fg': '#e6e6e6',
            'accent': '#0f4c75',
            'secondary': '#16213e',
            'success': '#4CAF50',
            'danger': '#f44336',
            'warning': '#ff9800',
            'info': '#2196F3'
        }
        
        # Переменные для хранения времени
        self.start_time_var = tk.StringVar(value="18:00")
        self.end_time_var = tk.StringVar(value="06:00")
        self.is_running = False
        self.scheduler_thread = None
        self.led_status = False  # Текущий статус фонарика
        
        # Настройка окна
        self.root.configure(bg=self.colors['bg'])
        
        self.setup_ui()
        
    def setup_ui(self):
        # Заголовок
        header_frame = tk.Frame(
            self.root, 
            bg=self.colors['accent'], 
            height=100,
            relief='flat'
        )
        header_frame.pack(fill="x", padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="💡 LED DIMMER",
            font=("Segoe UI", 28, "bold"),
            fg="white",
            bg=self.colors['accent']
        )
        title_label.pack(expand=True, pady=(10, 0))
        
        subtitle_label = tk.Label(
            header_frame,
            text="Автоматическое управление фонариком по расписанию",
            font=("Segoe UI", 10),
            fg="#b0b0b0",
            bg=self.colors['accent']
        )
        subtitle_label.pack(expand=True, pady=(0, 15))
        
        # Основной контейнер
        main_container = tk.Frame(
            self.root, 
            bg=self.colors['bg'], 
            padx=25, 
            pady=20
        )
        main_container.pack(fill="both", expand=True)
        
        # Карточка настройки времени
        time_card = tk.Frame(
            main_container,
            bg=self.colors['secondary'],
            relief='flat',
            borderwidth=0
        )
        time_card.pack(fill="x", pady=(0, 20))
        
        # Заголовок карточки
        card_header = tk.Frame(time_card, bg=self.colors['accent'], height=40)
        card_header.pack(fill="x")
        card_header.pack_propagate(False)
        
        tk.Label(
            card_header,
            text="⏰ Настройка времени работы",
            font=("Segoe UI", 12, "bold"),
            fg="white",
            bg=self.colors['accent']
        ).pack(expand=True)
        
        # Содержимое карточки
        card_content = tk.Frame(time_card, bg=self.colors['secondary'], padx=20, pady=20)
        card_content.pack(fill="both")
        
        # Время начала
        start_frame = tk.Frame(card_content, bg=self.colors['secondary'])
        start_frame.pack(fill="x", pady=(0, 15))
        
        tk.Label(
            start_frame,
            text="Время включения:",
            font=("Segoe UI", 11),
            bg=self.colors['secondary'],
            fg=self.colors['fg']
        ).pack(side="left", padx=(0, 15))
        
        # Стилизованное поле ввода времени
        self.start_time_entry = tk.Entry(
            start_frame,
            textvariable=self.start_time_var,
            font=("Segoe UI", 12, "bold"),
            width=10,
            justify="center",
            bg='#2c3e50',
            fg='white',
            insertbackground='white',
            relief='flat',
            borderwidth=2
        )
        self.start_time_entry.pack(side="left")
        
        tk.Label(
            start_frame,
            text="(например: 18:00 или 09:30)",
            font=("Segoe UI", 9),
            bg=self.colors['secondary'],
            fg='#95a5a6'
        ).pack(side="left", padx=(15, 0))
        
        # Время выключения
        end_frame = tk.Frame(card_content, bg=self.colors['secondary'])
        end_frame.pack(fill="x", pady=(0, 15))
        
        tk.Label(
            end_frame,
            text="Время выключения:",
            font=("Segoe UI", 11),
            bg=self.colors['secondary'],
            fg=self.colors['fg']
        ).pack(side="left", padx=(0, 15))
        
        self.end_time_entry = tk.Entry(
            end_frame,
            textvariable=self.end_time_var,
            font=("Segoe UI", 12, "bold"),
            width=10,
            justify="center",
            bg='#2c3e50',
            fg='white',
            insertbackground='white',
            relief='flat',
            borderwidth=2
        )
        self.end_time_entry.pack(side="left")
        
        tk.Label(
            end_frame,
            text="(например: 06:00 или 22:45)",
            font=("Segoe UI", 9),
            bg=self.colors['secondary'],
            fg='#95a5a6'
        ).pack(side="left", padx=(15, 0))
        
        # Информация о формате
        info_label = tk.Label(
            card_content,
            text="📝 Формат времени: ЧЧ:ММ (24-часовой). Например: 18:30 для 6:30 PM",
            font=("Segoe UI", 9),
            bg=self.colors['secondary'],
            fg='#3498db',
            justify="left"
        )
        info_label.pack(fill="x", pady=(10, 0))
        
        # Карточка статуса
        status_card = tk.Frame(
            main_container,
            bg=self.colors['secondary'],
            relief='flat'
        )
        status_card.pack(fill="x", pady=(0, 20))
        
        # Заголовок карточки статуса
        status_header = tk.Frame(status_card, bg=self.colors['accent'], height=40)
        status_header.pack(fill="x")
        status_header.pack_propagate(False)
        
        tk.Label(
            status_header,
            text="📊 Статус системы",
            font=("Segoe UI", 12, "bold"),
            fg="white",
            bg=self.colors['accent']
        ).pack(expand=True)
        
        # Содержимое карточки статуса
        status_content = tk.Frame(status_card, bg=self.colors['secondary'], padx=20, pady=20)
        status_content.pack(fill="both")
        
        # Индикатор статуса фонарика
        status_row = tk.Frame(status_content, bg=self.colors['secondary'])
        status_row.pack(fill="x", pady=(0, 15))
        
        tk.Label(
            status_row,
            text="Состояние фонарика:",
            font=("Segoe UI", 11),
            bg=self.colors['secondary'],
            fg=self.colors['fg']
        ).pack(side="left", padx=(0, 15))
        
        self.status_indicator = tk.Label(
            status_row,
            text="ВЫКЛЮЧЕН",
            font=("Segoe UI", 12, "bold"),
            bg=self.colors['danger'],
            fg="white",
            width=15,
            relief="ridge",
            borderwidth=2
        )
        self.status_indicator.pack(side="left")
        
        # Индикатор планировщика
        scheduler_row = tk.Frame(status_content, bg=self.colors['secondary'])
        scheduler_row.pack(fill="x")
        
        tk.Label(
            scheduler_row,
            text="Планировщик:",
            font=("Segoe UI", 11),
            bg=self.colors['secondary'],
            fg=self.colors['fg']
        ).pack(side="left", padx=(0, 15))
        
        self.scheduler_indicator = tk.Label(
            scheduler_row,
            text="ОСТАНОВЛЕН",
            font=("Segoe UI", 12, "bold"),
            bg=self.colors['danger'],
            fg="white",
            width=15,
            relief="ridge",
            borderwidth=2
        )
        self.scheduler_indicator.pack(side="left")
        
        # Карточка управления
        control_card = tk.Frame(
            main_container,
            bg=self.colors['secondary'],
            relief='flat'
        )
        control_card.pack(fill="x", pady=(0, 20))
        
        # Заголовок карточки управления
        control_header = tk.Frame(control_card, bg=self.colors['accent'], height=40)
        control_header.pack(fill="x")
        control_header.pack_propagate(False)
        
        tk.Label(
            control_header,
            text="🎛️ Управление",
            font=("Segoe UI", 12, "bold"),
            fg="white",
            bg=self.colors['accent']
        ).pack(expand=True)
        
        # Содержимое карточки управления
        control_content = tk.Frame(control_card, bg=self.colors['secondary'], padx=20, pady=20)
        control_content.pack(fill="both")
        
        # Кнопки автоматического управления
        auto_frame = tk.Frame(control_content, bg=self.colors['secondary'])
        auto_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(
            auto_frame,
            text="Автоматическое управление:",
            font=("Segoe UI", 11),
            bg=self.colors['secondary'],
            fg=self.colors['fg']
        ).pack(anchor="w", pady=(0, 10))
        
        button_container = tk.Frame(auto_frame, bg=self.colors['secondary'])
        button_container.pack(fill="x")
        
        # Кнопка запуска
        self.start_button = tk.Button(
            button_container,
            text="▶ ЗАПУСТИТЬ АВТОМАТИЧЕСКИЙ РЕЖИМ",
            command=self.start_scheduler,
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['success'],
            fg="white",
            activebackground="#45a049",
            activeforeground="white",
            relief="flat",
            height=2,
            width=30,
            cursor="hand2"
        )
        self.start_button.pack(side="left", padx=(0, 10))
        
        # Кнопка остановки
        self.stop_button = tk.Button(
            button_container,
            text="⏹ ОСТАНОВИТЬ",
            command=self.stop_scheduler,
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['danger'],
            fg="white",
            activebackground="#d32f2f",
            activeforeground="white",
            relief="flat",
            height=2,
            width=15,
            state="disabled",
            cursor="hand2"
        )
        self.stop_button.pack(side="left")
        
        # Ручное управление
        manual_frame = tk.Frame(control_content, bg=self.colors['secondary'])
        manual_frame.pack(fill="x")
        
        tk.Label(
            manual_frame,
            text="Ручное управление:",
            font=("Segoe UI", 11),
            bg=self.colors['secondary'],
            fg=self.colors['fg']
        ).pack(anchor="w", pady=(0, 10))
        
        manual_button_container = tk.Frame(manual_frame, bg=self.colors['secondary'])
        manual_button_container.pack(fill="x")
        
        # Кнопка ручного включения
        self.manual_on_button = tk.Button(
            manual_button_container,
            text="🔆 ВКЛЮЧИТЬ ФОНАРИК",
            command=self.turn_on_led,
            font=("Segoe UI", 10, "bold"),
            bg=self.colors['info'],
            fg="white",
            activebackground="#1976D2",
            activeforeground="white",
            relief="flat",
            height=2,
            width=20,
            cursor="hand2"
        )
        self.manual_on_button.pack(side="left", padx=(0, 10))
        
        # Кнопка ручного выключения
        self.manual_off_button = tk.Button(
            manual_button_container,
            text="🌙 ВЫКЛЮЧИТЬ ФОНАРИК",
            command=self.turn_off_led,
            font=("Segoe UI", 10, "bold"),
            bg='#9b59b6',
            fg="white",
            activebackground="#8e44ad",
            activeforeground="white",
            relief="flat",
            height=2,
            width=20,
            cursor="hand2"
        )
        self.manual_off_button.pack(side="left")
        
        # Карточка лога событий
        log_card = tk.Frame(
            main_container,
            bg=self.colors['secondary'],
            relief='flat'
        )
        log_card.pack(fill="both", expand=True, pady=(0, 0))
        
        # Заголовок карточки лога
        log_header = tk.Frame(log_card, bg=self.colors['accent'], height=40)
        log_header.pack(fill="x")
        log_header.pack_propagate(False)
        
        tk.Label(
            log_header,
            text="📝 Лог событий",
            font=("Segoe UI", 12, "bold"),
            fg="white",
            bg=self.colors['accent']
        ).pack(expand=True)
        
        # Поле лога
        log_frame = tk.Frame(log_card, bg=self.colors['secondary'])
        log_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Текстовое поле для лога с прокруткой
        self.log_text = tk.Text(
            log_frame,
            height=8,
            font=("Consolas", 10),
            bg='#2c3e50',
            fg='white',
            wrap="word",
            state="disabled",
            relief="flat",
            borderwidth=0
        )
        self.log_text.pack(side="left", fill="both", expand=True)
        
        # Полоса прокрутки
        scrollbar = tk.Scrollbar(log_frame, command=self.log_text.yview)
        scrollbar.pack(side="right", fill="y")
        self.log_text.config(yscrollcommand=scrollbar.set)
        
        # Футер
        footer_frame = tk.Frame(
            self.root, 
            bg=self.colors['accent'], 
            height=40
        )
        footer_frame.pack(fill="x", padx=0, pady=0)
        footer_frame.pack_propagate(False)
        
        current_time = datetime.now().strftime("%H:%M:%S")
        footer_text = f"© 2024 LED Dimmer | Текущее время: {current_time} | Для управления реальным фонариком"
        
        self.footer_label = tk.Label(
            footer_frame,
            text=footer_text,
            font=("Segoe UI", 9),
            fg="#b0b0b0",
            bg=self.colors['accent']
        )
        self.footer_label.pack(expand=True)
        
        # Логирование начального сообщения
        self.log_message("Система инициализирована. Готов к работе!")
        self.log_message(f"Время по умолчанию: включение в {self.start_time_var.get()}, выключение в {self.end_time_var.get()}")
        
        # Запуск обновления времени в футере
        self.update_footer_time()
        
    def update_footer_time(self):
        """Обновление времени в футере"""
        current_time = datetime.now().strftime("%H:%M:%S")
        footer_text = f"© 2024 LED Dimmer | Текущее время: {current_time} | Для управления реальным фонариком"
        self.footer_label.config(text=footer_text)
        self.root.after(1000, self.update_footer_time)
        
    def log_message(self, message):
        """Добавление сообщения в лог"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}"
        
        self.log_text.config(state="normal")
        
        # Цветовое кодирование сообщений
        if "ВКЛЮЧЕН" in message.upper():
            self.log_text.insert("end", formatted_message + "\n", "success")
        elif "ВЫКЛЮЧЕН" in message.upper():
            self.log_text.insert("end", formatted_message + "\n", "danger")
        elif "ОШИБКА" in message.upper():
            self.log_text.insert("end", formatted_message + "\n", "warning")
        elif "ЗАПУЩЕН" in message.upper():
            self.log_text.insert("end", formatted_message + "\n", "info")
        elif "ОСТАНОВЛЕН" in message.upper():
            self.log_text.insert("end", formatted_message + "\n", "warning")
        else:
            self.log_text.insert("end", formatted_message + "\n")
        
        self.log_text.see("end")
        self.log_text.config(state="disabled")
        
    def validate_time_format(self, time_str):
        """Проверка формата времени"""
        try:
            datetime.strptime(time_str, "%H:%M")
            return True
        except ValueError:
            return False
            
    def parse_time(self, time_str):
        """Преобразование строки во время"""
        return datetime.strptime(time_str, "%H:%M").time()
        
    def update_status_indicator(self):
        """Обновление индикатора статуса"""
        if self.led_status:
            self.status_indicator.config(text="ВКЛЮЧЕН", bg=self.colors['success'], fg="white")
        else:
            self.status_indicator.config(text="ВЫКЛЮЧЕН", bg=self.colors['danger'], fg="white")
        
    def turn_on_led(self):
        """Включение фонарика"""
        if not self.led_status:
            self.led_status = True
            self.update_status_indicator()
            self.log_message("✅ ФОНАРИК ВКЛЮЧЕН")
            
            # В реальном приложении здесь будет код для включения фонарика:
            # - GPIO.output(LED_PIN, GPIO.HIGH) для Raspberry Pi
            # - Или другой код управления устройством
            
    def turn_off_led(self):
        """Выключение фонарика"""
        if self.led_status:
            self.led_status = False
            self.update_status_indicator()
            self.log_message("🔴 ФОНАРИК ВЫКЛЮЧЕН")
            
            # В реальном приложении здесь будет код для выключения фонарика
        
    def start_scheduler(self):
        """Запуск автоматического планировщика"""
        if self.is_running:
            messagebox.showwarning("Внимание", "Планировщик уже запущен!")
            return
            
        # Проверка формата времени
        if not self.validate_time_format(self.start_time_var.get()):
            messagebox.showerror("Ошибка", 
                "Неверный формат времени начала!\n\n"
                "Используйте формат ЧЧ:ММ (24-часовой).\n"
                "Примеры: 08:30, 18:00, 22:45")
            return
            
        if not self.validate_time_format(self.end_time_var.get()):
            messagebox.showerror("Ошибка", 
                "Неверный формат времени окончания!\n\n"
                "Используйте формат ЧЧ:ММ (24-часовой).\n"
                "Примеры: 06:00, 23:30, 00:15")
            return
            
        start_time = self.parse_time(self.start_time_var.get())
        end_time = self.parse_time(self.end_time_var.get())
        
        # Проверка, что времена не одинаковые
        if start_time == end_time:
            messagebox.showerror("Ошибка", "Время включения и выключения не могут быть одинаковыми!")
            return
        
        # Запуск планировщика в отдельном потоке
        self.is_running = True
        self.start_button.config(state="disabled", bg="#95a5a6")
        self.stop_button.config(state="normal", bg=self.colors['danger'])
        self.scheduler_indicator.config(text="РАБОТАЕТ", bg=self.colors['success'])
        
        self.scheduler_thread = threading.Thread(target=self.run_scheduler, daemon=True)
        self.scheduler_thread.start()
        
        self.log_message("🚀 АВТОМАТИЧЕСКИЙ РЕЖИМ ЗАПУЩЕН")
        self.log_message(f"⏰ Включение будет в {self.start_time_var.get()}")
        self.log_message(f"⏰ Выключение будет в {self.end_time_var.get()}")
        
        # Проверка текущего времени и установка начального состояния
        current_time = datetime.now().time()
        if self.is_time_between(current_time, start_time, end_time):
            self.turn_on_led()
            self.log_message("🔍 Текущее время соответствует периоду работы - фонарик включен")
        else:
            self.turn_off_led()
            self.log_message("🔍 Текущее время НЕ соответствует периоду работы - фонарик выключен")
            
        # Показать информационное сообщение
        messagebox.showinfo("Планировщик запущен", 
            f"Автоматический режим активирован!\n\n"
            f"Фонарик будет включаться в: {self.start_time_var.get()}\n"
            f"Фонарик будет выключаться в: {self.end_time_var.get()}\n\n"
            f"Система работает в фоновом режиме.")
            
    def is_time_between(self, check_time, start_time, end_time):
        """Проверка, находится ли текущее время между start_time и end_time"""
        if start_time < end_time:
            # Нормальный случай: время начала меньше времени окончания
            return start_time <= check_time < end_time
        else:
            # Случай, когда время переходит через полночь
            return check_time >= start_time or check_time < end_time
    
    def stop_scheduler(self):
        """Остановка планировщика"""
        if not self.is_running:
            return
            
        self.is_running = False
        
        self.start_button.config(state="normal", bg=self.colors['success'])
        self.stop_button.config(state="disabled", bg="#95a5a6")
        self.scheduler_indicator.config(text="ОСТАНОВЛЕН", bg=self.colors['danger'])
        
        self.log_message("🛑 АВТОМАТИЧЕСКИЙ РЕЖИМ ОСТАНОВЛЕН")
        self.turn_off_led()
        
        # Показать сообщение об остановке
        messagebox.showinfo("Планировщик остановлен", 
            "Автоматический режим отключен.\n\n"
            "Фонарик выключен. Вы можете управлять им вручную или запустить автоматический режим снова.")
        
    def run_scheduler(self):
        """Запуск цикла планировщика"""
        last_check_minute = -1
        
        while self.is_running:
            try:
                current_time = datetime.now()
                
                # Проверяем каждую минуту (для экономии ресурсов)
                if current_time.minute != last_check_minute:
                    last_check_minute = current_time.minute
                    
                    current_time_only = current_time.time()
                    start_time = self.parse_time(self.start_time_var.get())
                    end_time = self.parse_time(self.end_time_var.get())
                    
                    # Получаем строковое представление текущего времени
                    current_str = current_time.strftime("%H:%M")
                    
                    # Проверяем точное совпадение с временем включения/выключения
                    if current_str == self.start_time_var.get():
                        self.log_message(f"⏰ Достигнуто время включения ({current_str})")
                        self.turn_on_led()
                    elif current_str == self.end_time_var.get():
                        self.log_message(f"⏰ Достигнуто время выключения ({current_str})")
                        self.turn_off_led()
                    
                    # Проверяем, должно ли фонарик быть включен в этот момент
                    should_be_on = self.is_time_between(current_time_only, start_time, end_time)
                    
                    # Корректируем статус, если нужно
                    if should_be_on and not self.led_status:
                        self.log_message(f"🔍 Проверка времени: должно быть ВКЛЮЧЕНО ({current_str})")
                        self.turn_on_led()
                    elif not should_be_on and self.led_status:
                        self.log_message(f"🔍 Проверка времени: должно быть ВЫКЛЮЧЕНО ({current_str})")
                        self.turn_off_led()
                
                time_module.sleep(1)  # Проверяем каждую секунду
                
            except Exception as e:
                error_msg = f"Ошибка в планировщике: {str(e)}"
                self.log_message(f"⚠️ {error_msg}")
                time_module.sleep(5)
            
    def on_closing(self):
        """Обработка закрытия окна"""
        if self.is_running:
            response = messagebox.askyesno(
                "Подтверждение", 
                "Автоматический режим работает. Вы уверены, что хотите выйти?\n\n"
                "При выходе планировщик будет остановлен."
            )
            if not response:
                return
            self.stop_scheduler()
        
        self.root.destroy()

def main():
    # Создаем главное окно
    root = tk.Tk()
    
    # Настраиваем стиль
    try:
        root.tk.call('source', 'azure.tcl')
        root.tk.call('set_theme', 'dark')
    except:
        pass
    
    # Создаем экземпляр приложения
    app = LEDDimmerApp(root)
    
    # Устанавливаем обработчик закрытия окна
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    
    # Центрирование окна на экране
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    
    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)
    
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    # Запускаем главный цикл
    root.mainloop()

if __name__ == "__main__":
    main()
