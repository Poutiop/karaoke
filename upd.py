from pygame import * # Імпортуємо всі функції з бібліотеки Pygame для створення візуалу та інтерфейсу.
import sounddevice as sd # Бібліотека для роботи з мікрофоном (запис та отримання звуку в реальному часі).
import scipy.io.wavfile as wav # Бібліотека для збереження аудіоданих у файл格式 .wav.
import numpy as np # Бібліотека для математичних операцій з масивами.
import math # Для плавного згасання індикатора, відблиску хвилі та руху супутника по орбіті.

# === Налаштування аудіо ===
fs = 44100 
chunk = 1024 
voice_file = "voice_record.wav" 
minus_track = "MinusDuHast.mp3"  

# Стан програми
is_recording = False 
recorded_frames = [] 
data = [0.0] * chunk 

# === Ініціалізація Pygame ===
init() 
mixer.init() 
mixer.music.set_volume(0.5) 

width, height = 900, 600 
screen = display.set_mode((width, height)) 
display.set_caption("Karaoke Studio") 
clock = time.Clock() 

# === Шрифти та Кольори ===
font.init() 
font_title = font.SysFont("Trebuchet MS", 50, bold=True)
font_btn = font.SysFont("Trebuchet MS", 24, bold=True)
font_indicator = font.SysFont("Arial", 20, bold=True) # Шрифт для індикатора REC

# Стримана, преміальна палітра (темна студійна тема)
BG_COLOR = (18, 20, 26)         # Глибокий графітовий фон
GRID_COLOR = (26, 29, 38)       # М'яка, ледь помітна сітка
ACCENT_PINK = (240, 80, 130)    # Спокійний рожевий
ACCENT_CYAN = (0, 200, 220)     # Приглушений бірюзовий
WAVE_COLOR = (0, 255, 150)      # Твоя оригінальна неоново-зелена доріжка

BTN_COLOR_IDLE = (35, 39, 51)   # Базовий колір кнопки
BTN_HOVER = (50, 56, 74)        # Колір при наведенні миші
BTN_COLOR_REC = (200, 45, 65)   # Солідний бордово-червоний під час запису

btn_rect = Rect(width // 2 - 150, height - 110, 300, 65)

# === Функція зворотного виклику для аудіо ===
def audio_callback(indata, frames, time_info, status):
   global data, recorded_frames, is_recording 
   
   # Оригінальний масштаб (чиста, тонка лінія)
   data = [(sample / 32768.0) * (height // 3.5) for sample in indata[:, 0].tolist()]

   if is_recording:
       recorded_frames.append(indata.copy())

# Стартуємо мікрофон
stream = sd.InputStream(callback=audio_callback, channels=1, samplerate=fs, blocksize=chunk, dtype='int16')
stream.start() 

# === Головний цикл програми ===
running = True 
while running: 
   mouse_pos = mouse.get_pos()
   button_hovered = btn_rect.collidepoint(mouse_pos)
   time_ms = time.get_ticks() 

   for e in event.get(): 
       if e.type == QUIT: 
           running = False 

       if e.type == MOUSEBUTTONDOWN: 
           if btn_rect.collidepoint(e.pos):
               if not is_recording: 
                   is_recording = True 
                   recorded_frames = []  
                   try:
                       mixer.music.load(minus_track) 
                       mixer.music.play() 
                   except: 
                       print("Мінусовку не знайдено, записуємо тільки голос.")
               else: 
                   is_recording = False 
                   mixer.music.stop() 

                   if recorded_frames: 
                       recording_np = np.concatenate(recorded_frames, axis=0)
                       wav.write(voice_file, fs, recording_np)
                       try:
                           mixer.music.load(minus_track) 
                           mixer.music.play() 
                           voice_sound = mixer.Sound(voice_file) 
                           voice_sound.play() 
                       except:
                           print("Помилка відтворення.")

   # === ШАР 1: Студійний фон ===
   screen.fill(BG_COLOR)
   
   # Малюємо тонку акуратну сітку
   for x in range(0, width, 60):
       draw.line(screen, GRID_COLOR, (x, 0), (x, height), 1)
   for y in range(0, height, 60):
       draw.line(screen, GRID_COLOR, (0, y), (width, y), 1)

   # === ШАР 2: Декоративні кола + Маленька кулька (Супутник) ===
   # Центр кола змістили трохи нижче і правіше (140, 140), а сам радіус тепер 85
   circle_x, circle_y = 140, 140
   circle_radius = 85
   draw.circle(screen, ACCENT_PINK, (circle_x, circle_y), circle_radius, width=2)
   
   # Розрахунок координат для маленької кульки навколо зменшеного рожевого кола
   orbit_radius = circle_radius + 15 # Відступ супутника від краю кола
   orbit_angle = time_ms * 0.0015 # Швидкість обертання
   satellite_x = int(circle_x + math.cos(orbit_angle) * orbit_radius)
   satellite_y = int(circle_y + math.sin(orbit_angle) * orbit_radius)
   # Малюємо маленький супутник
   draw.circle(screen, ACCENT_PINK, (satellite_x, satellite_y), 5)

   # Блакитне коло праворуч внизу
   draw.circle(screen, ACCENT_CYAN, (width - 100, height - 220), 70, width=2)

   # Заголовок програми англійською мовою по центру
   title_surface = font_title.render("KARAOKE STUDIO", True, 'white')
   screen.blit(title_surface, (width // 2 - title_surface.get_width() // 2, 40))

   # === ШАР 3: Аудіодоріжка (Класична тонка + Скляний відблиск) ===
   points = [] 
   reflected_points = [] 
   
   for i, sample in enumerate(data): 
       x = int(i * width / chunk)
       base_y = height / 2
       
       y = int(base_y + sample)
       y_reflect = int(base_y - sample * 0.4) 
       
       points.append((x, y)) 
       reflected_points.append((x, y_reflect))

   if len(points) > 1: 
       # 1. Легкий, дуже тьмяний відблиск
       draw.lines(screen, (0, 70, 45), False, reflected_points, 1)
       # 2. Твоя оригінальна тонка неонова лінія (товщина 2, ідеально чітка)
       draw.lines(screen, WAVE_COLOR, False, points, 2)

   # === ШАР 4: Інтерфейс та Кнопка ===
   if is_recording:
       current_btn_color = BTN_COLOR_REC
       btn_text = "STOP RECORDING"
   else:
       current_btn_color = BTN_HOVER if button_hovered else BTN_COLOR_IDLE
       btn_text = "START RECORD"

   # Малюємо кнопку
   draw.rect(screen, current_btn_color, btn_rect, border_radius=12)
   
   # Рамка кнопки
   border_color = 'white' if not is_recording else BTN_COLOR_REC
   draw.rect(screen, border_color, btn_rect, width=2, border_radius=12)

   # Текст кнопки
   text_surface = font_btn.render(btn_text, True, 'white')
   text_x = btn_rect.x + (btn_rect.width - text_surface.get_width()) // 2
   text_y = btn_rect.y + (btn_rect.height - text_surface.get_height()) // 2
   screen.blit(text_surface, (text_x, text_y))

   # === Акуратний індикатор запису (Зверху праворуч) ===
   if is_recording:
       pulse_val = int(127 + math.sin(time_ms * 0.007) * 128)
       blink_color = (pulse_val, 30, 50)
       
       rec_surface = font_indicator.render("• RECORDING", True, blink_color)
       screen.blit(rec_surface, (width - 150, 45))

   # === Оновлення екрану ===
   display.update() 
   clock.tick(60) 

# Завершення
stream.stop() 
quit()