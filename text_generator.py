#!/usr/bin/env python3
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import math
import os
import random

class LinearTextGenerator:
    def __init__(self):
        self.width = 800
        self.height = 200
        self.line_spacing = 4  # Увеличиваем расстояние по умолчанию
        self.line_thickness = 1  # Оставляем тонкими, но улучшим алгоритм
        self.rotation_angle = 0  # Убираем дефолтный наклон
        self.wave_amplitude = 20  # Базовая высота
        self.wave_frequency = 0.1
        self.roughness_frequency = 0.5  # Частота для контроля детализации шероховатости (по умолчанию 50)
        self.distortion_intensity = 0.3  # Сила применения искажающей функции (по умолчанию 30)
        self.base_font_size = 60  # Базовый размер для масштабирования
        self.line_color = (255, 255, 255)  # Цвет линий (по умолчанию белый)
        self.canvas_rotation = 0  # Поворот всего канваса (-90 до 90 градусов)
        self.background_noise_amp = 2.0  # Базовая амплитуда фоновых случайных колебаний
        self.font_family = "Arial"  # Семейство шрифта по умолчанию
        self.font_bold = False
        self.font_italic = False
        self.font_path = None  # Путь к кастомному шрифту (если выбран)
        
    def get_font_path(self):
        """Определяет путь к шрифту на основе настроек"""
        if self.font_path:
            return self.font_path
        
        base_name = "arial"
        if self.font_family.lower() == "times new roman":
            base_name = "times"
        
        suffix = ""
        if self.font_bold and self.font_italic:
            suffix = "bi"
        elif self.font_bold:
            suffix = "bd"
        elif self.font_italic:
            suffix = "i"
        
        font_name = f"{base_name}{suffix}.ttf"
        
        possible_paths = [
            font_name,
            f"/Windows/Fonts/{font_name}",
            f"/System/Library/Fonts/{font_name.capitalize()}",
            f"/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if self.font_bold else f"/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
        ]
        
        return possible_paths
    
    def create_base_text_image(self, text_lines, target_canvas_width=800, target_canvas_height=200):
        """Создает базовое изображение многострочного текста с адаптивным размером шрифта и центрированием"""
        if not text_lines:
            return None
            
        # Пытаемся загрузить шрифт
        font_paths = self.get_font_path()
        font_base = None
        for path in font_paths:
            try:
                font_base = ImageFont.truetype(path, 10)
                break
            except:
                continue
        if font_base is None:
            font_base = ImageFont.load_default()
        
        # Определяем оптимальный размер шрифта на основе самой длинной строки
        max_line = max(text_lines, key=len) if text_lines else ""
        optimal_font_size = self.calculate_optimal_font_size(max_line, font_base, target_canvas_width, target_canvas_height // len(text_lines) if text_lines else target_canvas_height)
        
        # Загружаем шрифт нужного размера
        font = None
        for path in font_paths:
            try:
                font = ImageFont.truetype(path, optimal_font_size)
                break
            except:
                continue
        if font is None:
            font = ImageFont.load_default()
        
        # Вычисляем размеры каждой строки и мин/макс отступы
        line_heights = []
        line_widths = []
        tops = []
        bottoms = []
        for line in text_lines:
            if not line:
                continue
            bbox = font.getbbox(line)
            line_widths.append(bbox[2] - bbox[0])
            line_heights.append(bbox[3] - bbox[1])
            tops.append(bbox[1])
            bottoms.append(bbox[3])
        
        if not line_heights:
            return None
        
        min_top = min(tops)
        # max_bottom = max(bottoms)
        
        max_width = max(line_widths)
        interline_spacing = optimal_font_size // 4
        
        # Вычисляем позиции y для каждой строки
        y_positions = []
        current_y = -min_top
        for i in range(len(line_heights) - 1):
            y_positions.append(current_y)
            current_y += line_heights[i] + interline_spacing
        y_positions.append(current_y)
        
        # Вычисляем общую высоту
        total_height = max(y_pos + bottom for y_pos, bottom in zip(y_positions, bottoms))
        
        # Создаем изображение
        img = Image.new('L', (max_width, int(total_height)), color=0)
        draw = ImageDraw.Draw(img)
        
        # Рисуем каждую строку
        for i, line in enumerate(text_lines):
            if not line:
                continue
            line_width = line_widths[i]
            x_centered = (max_width - line_width) // 2
            draw.text((x_centered, y_positions[i]), line, font=font, fill=255)
        
        return img
    
    def calculate_optimal_font_size(self, text, font_base, canvas_width, canvas_height):
        """Вычисляет оптимальный размер шрифта для заполнения canvas"""
        # Создаем временное изображение для тестирования
        temp_img = Image.new('L', (canvas_width * 2, canvas_height * 2), color=0)
        temp_draw = ImageDraw.Draw(temp_img)
        
        # Целевые размеры (оставляем место для зазоров и эффекта)
        target_width = canvas_width * 0.9  # Увеличили для "камеры ближе"
        target_height = canvas_height * 0.8  # Увеличили для "камеры ближе"
        
        # Бинарный поиск оптимального размера шрифта
        min_size, max_size = 10, 200
        optimal_size = 60
        
        while max_size - min_size > 1:
            test_size = (min_size + max_size) // 2
            
            try:
                test_font = ImageFont.truetype(font_base.path, test_size) if hasattr(font_base, 'path') else font_base
            except:
                test_font = ImageFont.load_default()
            
            bbox = temp_draw.textbbox((0, 0), text, font=test_font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            if text_width <= target_width and text_height <= target_height:
                optimal_size = test_size
                min_size = test_size
            else:
                max_size = test_size
        
        return max(10, min(optimal_size, 150))  # Ограничиваем разумными пределами
    
    def apply_line_effect(self, img):
        """Создает квадратную сетку для поворота линий под углом к тексту"""
        width, height = img.size
        
        # Определяем зазоры
        horizontal_margin = 50  # Фиксированный отступ
        vertical_margin = 50   # Фиксированный отступ
        
        # Делаем область генерации квадратной для корректного поворота сетки
        text_area_width = width + 2 * horizontal_margin
        text_area_height = height + 2 * vertical_margin
        
        # Берем максимальный размер и делаем квадрат с дополнительным запасом для поворота
        max_size = max(text_area_width, text_area_height)
        grid_size = int(max_size * 1.2)  # Уменьшили запас для "камеры ближе"
        
        result_width = grid_size
        result_height = grid_size
        
        # Масштаб для антиалиасинга
        aa_scale = 4
        grid_step = 2  # Шаг сетки для детализации
        
        # Создаем увеличенное изображение для антиалиасинга
        aa_width = result_width * aa_scale
        aa_height = result_height * aa_scale
        aa_result = Image.new('RGB', (aa_width, aa_height), color=(0, 0, 0))
        aa_draw = ImageDraw.Draw(aa_result)
        
        # Конвертируем в numpy array для обработки
        img_array = np.array(img)
        
        # Позиция текста в центре квадратного изображения
        text_center_x = result_width // 2
        text_center_y = result_height // 2
        
        # Позиция текста в увеличенном изображении (центрированная)
        aa_text_start_x = (text_center_x - width // 2) * aa_scale
        aa_text_start_y = (text_center_y - height // 2) * aa_scale
        
        # Рисуем линии сетки под углом (поворот канваса влияет только на направление линий)
        # Вычисляем шаг для линий в зависимости от угла поворота
        angle_rad = math.radians(self.canvas_rotation)
        
        # Вычисляем эффективную амплитуду фонового шума, масштабированную по distortion_intensity
        default_intensity = 0.3
        effective_background_amp = self.background_noise_amp * (self.distortion_intensity / default_intensity) if default_intensity != 0 else 0
        
        # Рисуем линии через весь квадрат
        num_lines = int(result_width // self.line_spacing) + 20  # Дополнительные линии для запаса
        
        is_horizontal = abs(self.canvas_rotation) < 45
        
        for line_idx in range(-num_lines//2, num_lines//2):
            line_points = []
            
            # Базовая позиция линии (перпендикулярно к направлению поворота)
            if is_horizontal:
                # Горизонтальные линии с наклоном
                base_offset = line_idx * self.line_spacing
                
                for x in range(0, aa_width, grid_step * aa_scale):
                    # Y позиция с учетом поворота линии
                    line_y = aa_height // 2 + base_offset * aa_scale + (x - aa_width/2) * math.tan(angle_rad)
                    
                    if 0 <= line_y < aa_height:
                        # Проверяем, есть ли под этой точкой текст
                        orig_x = x // aa_scale
                        orig_y = int(line_y) // aa_scale
                        height_offset = 0
                        
                        # Всегда добавляем фоновый шум
                        random.seed(orig_x * 1000 + orig_y)
                        background_noise = random.uniform(-effective_background_amp, effective_background_amp)
                        height_offset += background_noise
                        
                        # Проверяем, попадает ли точка в область текста
                        if aa_text_start_x <= x < aa_text_start_x + width * aa_scale and aa_text_start_y <= line_y < aa_text_start_y + height * aa_scale:
                            img_x = (x - aa_text_start_x) // aa_scale
                            img_y = (int(line_y) - aa_text_start_y) // aa_scale
                            
                            if 0 <= img_x < width and 0 <= img_y < height:
                                # Вычисляем высоту на основе расстояния до ближайшего края текста
                                distance_to_edge = self.calculate_distance_to_text_edge(img_array, img_x, img_y, width, height)
                                
                                if distance_to_edge > 0:
                                    # Создаем плато используя другой подход - ограничиваем максимальную высоту
                                    max_distance = 12
                                    normalized_distance = min(distance_to_edge / max_distance, 1.0)
                                    
                                    # Создаем плато: если далеко от края, то полная высота
                                    if distance_to_edge >= 6:
                                        # Плато - максимальная высота для всех точек далеко от края
                                        height_factor = 1.0
                                    else:
                                        # Плавный подъем к плато от края
                                        height_factor = (distance_to_edge / 6.0) ** 0.5  # Корень для более быстрого подъема
                                    
                                    # Вычисляем базовую высоту без искажений
                                    base_height = height_factor * self.wave_amplitude
                                    
                                    # Добавляем контролируемую синусоидальную шероховатость
                                    roughness = (math.sin(orig_x * self.roughness_frequency) * math.cos(orig_y * self.roughness_frequency * 0.8) + 
                                               math.sin(orig_x * self.roughness_frequency * 0.5 + orig_y * self.roughness_frequency * 0.4))
                                    
                                    # Добавляем случайный коэффициент для вариации размера сдвига
                                    random_coefficient = random.uniform(0.5, 2.0)
                                    
                                    # Применяем искажение с контролируемой интенсивностью и случайным коэффициентом
                                    height_offset += base_height * (1 + roughness * self.distortion_intensity * random_coefficient)
                        
                        # Смещаем точку вверх (отрицательное значение = вверх на экране)
                        final_y = line_y - height_offset
                        
                        line_points.append((x, final_y))
            else:
                # Вертикальные линии с наклоном (для углов больше 45 градусов)
                base_offset = line_idx * self.line_spacing
                
                for y in range(0, aa_height, grid_step * aa_scale):
                    # X позиция с учетом поворота линии  
                    line_x = aa_width // 2 + base_offset * aa_scale + (y - aa_height/2) / math.tan(angle_rad) if math.tan(angle_rad) != 0 else aa_width // 2
                    
                    if 0 <= line_x < aa_width:
                        # Проверяем, есть ли под этой точкой текст
                        orig_x = int(line_x) // aa_scale
                        orig_y = y // aa_scale
                        height_offset = 0
                        
                        # Всегда добавляем фоновый шум
                        random.seed(orig_x * 1000 + orig_y)
                        background_noise = random.uniform(-effective_background_amp, effective_background_amp)
                        height_offset += background_noise
                        
                        # Проверяем, попадает ли точка в область текста
                        if aa_text_start_x <= line_x < aa_text_start_x + width * aa_scale and aa_text_start_y <= y < aa_text_start_y + height * aa_scale:
                            img_x = (int(line_x) - aa_text_start_x) // aa_scale
                            img_y = (y - aa_text_start_y) // aa_scale
                            
                            if 0 <= img_x < width and 0 <= img_y < height:
                                # Вычисляем высоту на основе расстояния до ближайшего края текста
                                distance_to_edge = self.calculate_distance_to_text_edge(img_array, img_x, img_y, width, height)
                                
                                if distance_to_edge > 0:
                                    max_distance = 12
                                    
                                    if distance_to_edge >= 6:
                                        height_factor = 1.0
                                    else:
                                        height_factor = (distance_to_edge / 6.0) ** 0.5
                                    
                                    base_height = height_factor * self.wave_amplitude
                                    
                                    roughness = (math.sin(orig_x * self.roughness_frequency) * math.cos(orig_y * self.roughness_frequency * 0.8) + 
                                               math.sin(orig_x * self.roughness_frequency * 0.5 + orig_y * self.roughness_frequency * 0.4))
                                    
                                    random_coefficient = random.uniform(0.5, 2.0)
                                    
                                    height_offset += base_height * (1 + roughness * self.distortion_intensity * random_coefficient)
                        
                        # Для вертикальных линий смещаем перпендикулярно направлению линии
                        sin_angle = math.sin(angle_rad)
                        cos_angle = math.cos(angle_rad)
                        final_x = line_x - height_offset * sin_angle
                        final_y = y - height_offset * cos_angle
                        
                        line_points.append((final_x, final_y))
            
            # Интерполируем между рассчитанными точками для плавности
            if len(line_points) > 1:
                interpolated_points = []
                
                if is_horizontal:
                    coord_index = 0  # x
                else:
                    coord_index = 1  # y
                
                for i in range(len(line_points) - 1):
                    p1 = line_points[i]
                    p2 = line_points[i+1]
                    interpolated_points.append(p1)
                    
                    c1 = p1[coord_index]
                    c2 = p2[coord_index]
                    
                    step = 1 if c1 < c2 else -1
                    start = int(c1) + step
                    stop = int(c2)
                    
                    for interp_coord in range(start, stop, step):
                        alpha = (interp_coord - c1) / (c2 - c1) if c2 != c1 else 0
                        
                        if is_horizontal:
                            interp_y = p1[1] + alpha * (p2[1] - p1[1])
                            interpolated_points.append((interp_coord, interp_y))
                        else:
                            interp_x = p1[0] + alpha * (p2[0] - p1[0])
                            interpolated_points.append((interp_x, interp_coord))
                
                interpolated_points.append(line_points[-1])
                
                # Рисуем линию
                aa_draw.line(interpolated_points, fill=self.line_color, width=aa_scale, joint="curve")
        
        # Масштабируем обратно к оригинальному размеру с антиалиасингом
        result = aa_result.resize((result_width, result_height), Image.Resampling.LANCZOS)
        
        return result
    
    def calculate_distance_to_text_edge(self, img_array, x, y, width, height):
        """Вычисляет расстояние от точки до ближайшего края текста"""
        current_pixel = img_array[y, x]
        
        # Если мы не в области текста, возвращаем 0
        if current_pixel <= 50:
            return 0
        
        # Ищем минимальное расстояние до края в радиусе
        min_distance_to_edge = float('inf')
        search_radius = 15
        
        for dy in range(-search_radius, search_radius + 1):
            for dx in range(-search_radius, search_radius + 1):
                check_x = x + dx
                check_y = y + dy
                
                # Проверяем границы
                if 0 <= check_x < width and 0 <= check_y < height:
                    check_pixel = img_array[check_y, check_x]
                    
                    # Если нашли край (переход от текста к фону)
                    if check_pixel <= 50:
                        distance = math.sqrt(dx*dx + dy*dy)
                        min_distance_to_edge = min(min_distance_to_edge, distance)
                else:
                    # Край изображения тоже считается краем
                    distance = math.sqrt(dx*dx + dy*dy)
                    min_distance_to_edge = min(min_distance_to_edge, distance)
        
        return min_distance_to_edge if min_distance_to_edge != float('inf') else 0
    
    def generate_text_image(self, text_lines, canvas_width=800, canvas_height=200):
        """Генерирует итоговое изображение с эффектом, адаптированное под размеры canvas"""
        if not text_lines:
            return None
            
        base_img = self.create_base_text_image(text_lines, canvas_width, canvas_height)
        if base_img is None:
            return None
            
        result_img = self.apply_line_effect(base_img)
        return result_img

class TextGeneratorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Генератор стилизованного текста")
        self.root.geometry("900x700")
        
        self.generator = LinearTextGenerator()
        self.current_image = None
        
        # Rotation variables
        self.rotation_x = 0  # Поворот вокруг X-оси (наклон вверх/вниз)
        self.rotation_y = 0  # Поворот вокруг Y-оси (поворот влево/вправо)
        self.rotation_z = 0  # Поворот вокруг Z-оси (плоскостной поворот)
        
        # Zoom variables
        self.zoom_factor = 1.0
        self.min_zoom = 0.2
        self.max_zoom = 4.0  # Увеличили максимальный зум
        
        # Pan (перемещение) variables
        self.pan_x = 0
        self.pan_y = 0
        self.dragging = False
        self.last_mouse_x = 0
        self.last_mouse_y = 0
        
        # Original transformed image cache
        self.original_transformed = None
        
        # Font settings
        self.font_family_var = tk.StringVar(value="Arial")
        self.font_bold_var = tk.BooleanVar(value=False)
        self.font_italic_var = tk.BooleanVar(value=False)
        self.font_path = None
        self.font_label_text = tk.StringVar(value="По умолчанию")
        
        self.create_widgets()
    
    def create_widgets(self):
        # Основной фрейм
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Поле ввода текста (многострочное)
        ttk.Label(main_frame, text="Введите текст (поддержка \\n для переноса строки):").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.text_entry = tk.Text(main_frame, width=50, height=5, font=('Arial', 12))
        self.text_entry.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        self.text_entry.bind('<Return>', lambda e: self.generate_image())
        
        # Настройки
        settings_frame = ttk.LabelFrame(main_frame, text="Настройки", padding="5")
        settings_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Расстояние между линиями
        ttk.Label(settings_frame, text="Расстояние между линиями:").grid(row=0, column=0, sticky=tk.W)
        self.line_spacing_var = tk.IntVar(value=4)  # Новое значение по умолчанию
        line_spacing_scale = ttk.Scale(settings_frame, from_=1, to=8, variable=self.line_spacing_var, orient=tk.HORIZONTAL)
        line_spacing_scale.configure(command=lambda val: self.line_spacing_var.set(int(float(val))))
        line_spacing_scale.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0))
        ttk.Label(settings_frame, textvariable=self.line_spacing_var).grid(row=0, column=2, padx=(5, 0))
        
        # Высота букв
        ttk.Label(settings_frame, text="Высота:").grid(row=1, column=0, sticky=tk.W)
        self.wave_amplitude_var = tk.IntVar(value=20)
        wave_amplitude_scale = ttk.Scale(settings_frame, from_=5, to=50, variable=self.wave_amplitude_var, orient=tk.HORIZONTAL)
        wave_amplitude_scale.configure(command=lambda val: self.wave_amplitude_var.set(int(float(val))))
        wave_amplitude_scale.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 0))
        ttk.Label(settings_frame, textvariable=self.wave_amplitude_var).grid(row=1, column=2, padx=(5, 0))
        
        # Искажения
        ttk.Label(settings_frame, text="Искажения:").grid(row=2, column=0, sticky=tk.W)
        self.distortion_intensity_var = tk.IntVar(value=30)  # 30 по умолчанию
        distortion_scale = ttk.Scale(settings_frame, from_=0, to=60, variable=self.distortion_intensity_var, orient=tk.HORIZONTAL)
        distortion_scale.configure(command=lambda val: self.distortion_intensity_var.set(int(float(val))))
        distortion_scale.grid(row=2, column=1, sticky=(tk.W, tk.E), padx=(10, 0))
        ttk.Label(settings_frame, textvariable=self.distortion_intensity_var).grid(row=2, column=2, padx=(5, 0))
        
        # Частота шероховатости
        ttk.Label(settings_frame, text="Детализация:").grid(row=3, column=0, sticky=tk.W)
        self.roughness_frequency_var = tk.IntVar(value=50)  # 50 по умолчанию
        frequency_scale = ttk.Scale(settings_frame, from_=5, to=100, variable=self.roughness_frequency_var, orient=tk.HORIZONTAL)
        frequency_scale.configure(command=lambda val: self.roughness_frequency_var.set(int(float(val))))
        frequency_scale.grid(row=3, column=1, sticky=(tk.W, tk.E), padx=(10, 0))
        ttk.Label(settings_frame, textvariable=self.roughness_frequency_var).grid(row=3, column=2, padx=(5, 0))
        
        # Поворот канваса
        ttk.Label(settings_frame, text="Поворот канваса:").grid(row=4, column=0, sticky=tk.W)
        self.canvas_rotation_var = tk.IntVar(value=0)  # 0 градусов по умолчанию
        canvas_rotation_scale = ttk.Scale(settings_frame, from_=-90, to=90, variable=self.canvas_rotation_var, orient=tk.HORIZONTAL)
        canvas_rotation_scale.configure(command=lambda val: self.canvas_rotation_var.set(int(float(val))))
        canvas_rotation_scale.grid(row=4, column=1, sticky=(tk.W, tk.E), padx=(10, 0))
        ttk.Label(settings_frame, textvariable=self.canvas_rotation_var).grid(row=4, column=2, padx=(5, 0))
        
        # Цвет линий
        ttk.Label(settings_frame, text="Цвет линий:").grid(row=5, column=0, sticky=tk.W)
        self.line_color = (255, 255, 255)  # Белый по умолчанию
        self.color_button = ttk.Button(settings_frame, text="Выбрать цвет", command=self.choose_color)
        self.color_button.grid(row=5, column=1, sticky=(tk.W, tk.E), padx=(10, 0))
        self.color_label = ttk.Label(settings_frame, text="Белый")
        self.color_label.grid(row=5, column=2, padx=(5, 0))
        
        # Кастомный шрифт
        ttk.Label(settings_frame, text="Шрифт (кастомный):").grid(row=6, column=0, sticky=tk.W)
        self.font_button = ttk.Button(settings_frame, text="Выбрать файл шрифта", command=self.choose_font_file)
        self.font_button.grid(row=6, column=1, sticky=(tk.W, tk.E), padx=(10, 0))
        ttk.Label(settings_frame, textvariable=self.font_label_text).grid(row=6, column=2, padx=(5, 0))
        
        # Семейство шрифта
        ttk.Label(settings_frame, text="Семейство шрифта:").grid(row=7, column=0, sticky=tk.W)
        font_families = ["Arial", "Times New Roman"]
        self.font_family_combo = ttk.Combobox(settings_frame, textvariable=self.font_family_var, values=font_families, state="readonly")
        self.font_family_combo.grid(row=7, column=1, sticky=(tk.W, tk.E), padx=(10, 0))
        
        # Жирный и курсив
        ttk.Checkbutton(settings_frame, text="Жирный", variable=self.font_bold_var).grid(row=8, column=1, sticky=tk.W, padx=(10, 0))
        ttk.Checkbutton(settings_frame, text="Курсив", variable=self.font_italic_var).grid(row=8, column=1, sticky=tk.E, padx=(10, 0))
        
        # Кнопки
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="Генерировать", command=self.generate_image).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Сохранить", command=self.save_image).pack(side=tk.LEFT)
        
        # Область предпросмотра
        preview_frame = ttk.LabelFrame(main_frame, text="Предпросмотр", padding="5")
        preview_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        
        # Canvas для отображения изображения
        self.canvas = tk.Canvas(preview_frame, width=800, height=200, bg='black')
        self.canvas.pack(pady=(0, 10))
        
        # Bind mouse events for zoom and pan
        self.canvas.bind("<MouseWheel>", self.on_mouse_wheel)  # Windows/macOS
        self.canvas.bind("<Button-4>", self.on_mouse_wheel)    # Linux scroll up
        self.canvas.bind("<Button-5>", self.on_mouse_wheel)    # Linux scroll down
        
        # Mouse drag events for panning
        self.canvas.bind("<ButtonPress-1>", self.on_mouse_press)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_release)
        
        # Слайдеры для поворотов
        rotation_frame = ttk.Frame(preview_frame)
        rotation_frame.pack(fill=tk.X)
        
        # Поворот X (наклон вверх/вниз)
        ttk.Label(rotation_frame, text="Поворот X:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.rotation_x_var = tk.IntVar(value=0)
        rotation_x_scale = ttk.Scale(rotation_frame, from_=-45, to=45, variable=self.rotation_x_var, orient=tk.HORIZONTAL, length=150)
        rotation_x_scale.configure(command=lambda val: self.on_rotation_x_change(val))
        rotation_x_scale.grid(row=0, column=1, padx=(0, 5))
        ttk.Label(rotation_frame, textvariable=self.rotation_x_var).grid(row=0, column=2, padx=(5, 20))
        
        # Поворот Y (поворот влево/вправо)
        ttk.Label(rotation_frame, text="Поворот Y:").grid(row=0, column=3, sticky=tk.W, padx=(0, 10))
        self.rotation_y_var = tk.IntVar(value=0)
        rotation_y_scale = ttk.Scale(rotation_frame, from_=-45, to=45, variable=self.rotation_y_var, orient=tk.HORIZONTAL, length=150)
        rotation_y_scale.configure(command=lambda val: self.on_rotation_y_change(val))
        rotation_y_scale.grid(row=0, column=4, padx=(0, 5))
        ttk.Label(rotation_frame, textvariable=self.rotation_y_var).grid(row=0, column=5, padx=(5, 20))
        
        # Поворот Z (плоскостной поворот)
        ttk.Label(rotation_frame, text="Поворот Z:").grid(row=0, column=6, sticky=tk.W, padx=(0, 10))
        self.rotation_z_var = tk.IntVar(value=0)
        rotation_z_scale = ttk.Scale(rotation_frame, from_=-180, to=180, variable=self.rotation_z_var, orient=tk.HORIZONTAL, length=150)
        rotation_z_scale.configure(command=lambda val: self.on_rotation_z_change(val))
        rotation_z_scale.grid(row=0, column=7, padx=(0, 5))
        ttk.Label(rotation_frame, textvariable=self.rotation_z_var).grid(row=0, column=8, padx=(5, 0))
        
        # Настройка растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)
        settings_frame.columnconfigure(1, weight=1)
        
        # Устанавливаем пример текста
        self.text_entry.insert(tk.END, "ПРИМЕР")
        # Не генерируем сразу, чтобы избежать проблемы с позиционированием
    
    def choose_font_file(self):
        """Открывает диалог выбора шрифта"""
        filename = filedialog.askopenfilename(
            title="Выберите шрифт",
            filetypes=[("TTF files", "*.ttf"), ("All files", "*.*")]
        )
        if filename:
            self.font_path = filename
            font_name = os.path.basename(filename)
            self.font_label_text.set(font_name)
    
    def on_rotation_x_change(self, val):
        """Обработчик изменения поворота X"""
        self.rotation_x_var.set(int(float(val)))
        self.rotation_x = self.rotation_x_var.get()
        if self.current_image:
            self.original_transformed = None
            self.display_rotated_image()
    
    def on_rotation_y_change(self, val):
        """Обработчик изменения поворота Y"""
        self.rotation_y_var.set(int(float(val)))
        self.rotation_y = self.rotation_y_var.get()
        if self.current_image:
            self.original_transformed = None
            self.display_rotated_image()
    
    def on_rotation_z_change(self, val):
        """Обработчик изменения поворота Z"""
        self.rotation_z_var.set(int(float(val)))
        self.rotation_z = self.rotation_z_var.get()
        if self.current_image:
            self.original_transformed = None
            self.display_rotated_image()
    
    def on_mouse_wheel(self, event):
        """Обработчик колесика мыши для зума"""
        if not self.current_image:
            return
            
        # Определяем направление прокрутки
        if event.num == 4 or event.delta > 0:  # Прокрутка вверх
            zoom_delta = 1.1
        elif event.num == 5 or event.delta < 0:  # Прокрутка вниз
            zoom_delta = 0.9
        else:
            return
            
        # Обновляем коэффициент зума с ограничениями
        new_zoom = self.zoom_factor * zoom_delta
        self.zoom_factor = max(self.min_zoom, min(self.max_zoom, new_zoom))
        
        # Перерисовываем изображение с новым зумом
        self.display_rotated_image()
    
    def on_mouse_press(self, event):
        """Начало перетаскивания"""
        if not self.current_image:
            return
        self.dragging = True
        self.last_mouse_x = event.x
        self.last_mouse_y = event.y
    
    def on_mouse_drag(self, event):
        """Перетаскивание изображения"""
        if not self.current_image or not self.dragging:
            return
        
        # Вычисляем смещение
        dx = event.x - self.last_mouse_x
        dy = event.y - self.last_mouse_y
        
        # Обновляем позицию панорамирования
        self.pan_x += dx
        self.pan_y += dy
        
        # Сохраняем текущую позицию мыши
        self.last_mouse_x = event.x
        self.last_mouse_y = event.y
        
        # Перерисовываем изображение
        self.display_rotated_image()
    
    def on_mouse_release(self, event):
        """Окончание перетаскивания"""
        self.dragging = False
    
    def choose_color(self):
        """Открывает диалог выбора цвета"""
        from tkinter import colorchooser
        color = colorchooser.askcolor(color=self.line_color, title="Выберите цвет линий")
        if color[0]:  # Если цвет был выбран
            self.line_color = tuple(int(c) for c in color[0])
            # Обновляем текст кнопки
            color_name = f"RGB({self.line_color[0]}, {self.line_color[1]}, {self.line_color[2]})"
            self.color_label.config(text=color_name)
    
    def apply_3d_rotation(self, image):
        """Применяет простой 3D-эффект используя масштабирование и наклон"""
        if abs(self.rotation_x) < 0.1 and abs(self.rotation_y) < 0.1:
            return image
            
        width, height = image.size
        
        # Ограничиваем углы для стабильности
        rx = max(-30, min(30, self.rotation_x))  
        ry = max(-30, min(30, self.rotation_y))
        
        # Простая имитация 3D через масштабирование и наклон
        # Поворот вокруг Y-оси (горизонтальный наклон)
        y_factor = math.cos(math.radians(ry))  # Сжатие по ширине
        y_skew = math.sin(math.radians(ry)) * 0.3  # Наклон
        
        # Поворот вокруг X-оси (вертикальный наклон) 
        x_factor = math.cos(math.radians(rx))  # Сжатие по высоте
        x_skew = math.sin(math.radians(rx)) * 0.3  # Наклон
        
        # Новые размеры с учетом искажений
        new_width = int(width * abs(y_factor) + height * abs(y_skew) + 40)
        new_height = int(height * abs(x_factor) + width * abs(x_skew) + 40)
        
        # Создаем новое изображение
        result = Image.new('RGB', (new_width, new_height), (0, 0, 0))
        
        # Центры изображений
        old_cx, old_cy = width // 2, height // 2
        new_cx, new_cy = new_width // 2, new_height // 2
        
        # Применяем трансформацию к каждому пикселю
        for y in range(height):
            for x in range(width):
                pixel = image.getpixel((x, y))
                
                # Пропускаем черные пиксели
                if isinstance(pixel, tuple) and sum(pixel) < 10:
                    continue
                elif isinstance(pixel, int) and pixel < 10:
                    continue
                
                # Смещаем к центру
                rel_x = x - old_cx
                rel_y = y - old_cy
                
                # Применяем 3D-трансформацию
                new_x = rel_x * y_factor + rel_y * y_skew
                new_y = rel_y * x_factor + rel_x * x_skew
                
                # Возвращаем к абсолютным координатам
                final_x = int(new_x + new_cx)
                final_y = int(new_y + new_cy)
                
                # Проверяем границы и устанавливаем пиксель
                if 0 <= final_x < new_width and 0 <= final_y < new_height:
                    if isinstance(pixel, int):
                        result.putpixel((final_x, final_y), (pixel, pixel, pixel))
                    else:
                        result.putpixel((final_x, final_y), pixel)
        
        return result

    def display_rotated_image(self):
        """Отображает повернутое изображение с простым зумом"""
        if not self.current_image:
            return
            
        try:
            # Пересчитываем трансформированное изображение только при изменении поворотов
            need_transform = (self.original_transformed is None or 
                            abs(self.rotation_x) > 0.1 or 
                            abs(self.rotation_y) > 0.1 or 
                            abs(self.rotation_z) > 0.1)
            
            if need_transform:
                # Применяем 3D-поворот
                if abs(self.rotation_x) > 0.1 or abs(self.rotation_y) > 0.1:
                    self.original_transformed = self.apply_3d_rotation(self.current_image)
                else:
                    self.original_transformed = self.current_image
                
                # Применяем плоскостной поворот (Z-ось)
                if abs(self.rotation_z) > 0.1:
                    self.original_transformed = self.original_transformed.rotate(
                        self.rotation_z, expand=True, fillcolor=(0, 0, 0))
            
            # Получаем размеры canvas
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()
            
            # Простое масштабирование
            display_width = int(self.original_transformed.width * self.zoom_factor)
            display_height = int(self.original_transformed.height * self.zoom_factor)
            
            if display_width <= 0 or display_height <= 0:
                return
            
            # Используем NEAREST для увеличений больше 1.5x, LANCZOS для остальных
            if self.zoom_factor > 1.5:
                resampling = Image.Resampling.NEAREST
            else:
                resampling = Image.Resampling.LANCZOS
                
            displayed_img = self.original_transformed.resize(
                (display_width, display_height), resampling)
            
            # Центрируем изображение с учетом панорамирования
            x = (canvas_width - display_width) // 2 + self.pan_x
            y = (canvas_height - display_height) // 2 + self.pan_y
            
            from PIL import ImageTk
            self.photo = ImageTk.PhotoImage(displayed_img)
            
            self.canvas.delete("all")
            self.canvas.create_image(x, y, anchor=tk.NW, image=self.photo)
            
        except Exception as e:
            print(f"Ошибка отображения: {e}")

    def update_generator_settings(self):
        """Обновляет настройки генератора"""
        self.generator.line_spacing = self.line_spacing_var.get()
        self.generator.wave_amplitude = self.wave_amplitude_var.get()
        # Преобразуем интенсивность искажений (0-60 -> 0.0-0.6)
        self.generator.distortion_intensity = self.distortion_intensity_var.get() / 100.0
        # Преобразуем частоту из целых чисел в дробные (5-100 -> 0.05-1.0)
        self.generator.roughness_frequency = self.roughness_frequency_var.get() / 100.0
        # Обновляем поворот канваса
        self.generator.canvas_rotation = self.canvas_rotation_var.get()
        # Обновляем цвет линий
        self.generator.line_color = self.line_color
        # Обновляем шрифт
        self.generator.font_family = self.font_family_var.get()
        self.generator.font_bold = self.font_bold_var.get()
        self.generator.font_italic = self.font_italic_var.get()
        self.generator.font_path = self.font_path
    
    def generate_image(self):
        """Генерирует изображение"""
        text = self.text_entry.get("1.0", tk.END).strip().replace('\\n', '\n')
        if not text:
            return
        
        # Разделяем текст на строки
        text_lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        try:
            self.update_generator_settings()
            
            # Получаем размеры canvas
            canvas_width = self.canvas.winfo_width() if self.canvas.winfo_width() > 1 else 800
            canvas_height = self.canvas.winfo_height() if self.canvas.winfo_height() > 1 else 200
            
            self.current_image = self.generator.generate_text_image(text_lines, canvas_width, canvas_height)
            
            if self.current_image:
                # Сбрасываем все трансформации при новой генерации
                self.rotation_x = 0
                self.rotation_y = 0
                self.rotation_z = 0
                self.pan_x = 0
                self.pan_y = 0
                self.original_transformed = None
                
                # Обновляем слайдеры
                self.rotation_x_var.set(0)
                self.rotation_y_var.set(0)
                self.rotation_z_var.set(0)
                
                # Устанавливаем zoom_factor чтобы изображение помещалось в canvas
                img_w, img_h = self.current_image.size
                self.zoom_factor = min(canvas_width / img_w, canvas_height / img_h)
                
                # Используем метод отображения с поддержкой трансформаций
                self.display_rotated_image()
                
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать изображение: {str(e)}")
    
    def save_image(self):
        """Сохраняет изображение с высоким качеством, учитывая текущие настройки камеры"""
        if self.current_image is None:
            messagebox.showwarning("Предупреждение", "Сначала создайте изображение")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
            initialfile=f"styled_text_{self.text_entry.get("1.0", tk.END).replace(' ', '_').replace('\n', '_')}.png"
        )
        
        if filename:
            try:
                # Создаем высококачественную версию для сохранения
                save_image = self.create_high_quality_save_image()
                save_image.save(filename)
                messagebox.showinfo("Успешно", f"Изображение сохранено: {filename}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить изображение: {str(e)}")
    
    def create_high_quality_save_image(self):
        """Создает изображение высокого качества с учетом всех текущих настроек"""
        text = self.text_entry.get("1.0", tk.END).strip().replace('\\n', '\n')
        if not text:
            return self.current_image
        
        # Разделяем текст на строки
        text_lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        try:
            # Сохраняем текущие настройки
            current_settings = {
                'line_spacing': self.generator.line_spacing,
                'wave_amplitude': self.generator.wave_amplitude,
                'distortion_intensity': self.generator.distortion_intensity,
                'roughness_frequency': self.generator.roughness_frequency,
                'rotation_angle': self.generator.rotation_angle,
                'font_family': self.generator.font_family,
                'font_bold': self.generator.font_bold,
                'font_italic': self.generator.font_italic,
                'font_path': self.generator.font_path
            }
            
            # Обновляем настройки генератора
            self.update_generator_settings()
            
            # Вычисляем размеры для сохранения с учетом зума
            # Базовые размеры увеличиваем в зависимости от zoom_factor
            base_width = 1600  # Высокое разрешение для сохранения
            base_height = 400
            
            supersample = 5.0
            
            # Учитываем zoom_factor для размера генерации
            save_width = int(base_width * self.zoom_factor * supersample)
            save_height = int(base_height * self.zoom_factor * supersample)
            
            # Генерируем изображение в высоком разрешении
            high_res_image = self.generator.generate_text_image(text_lines, save_width, save_height)
            
            if high_res_image is None:
                return self.current_image
            
            # Применяем трансформации как в обычном отображении
            final_image = high_res_image
            
            # Применяем 3D-поворот если нужно
            if abs(self.rotation_x) > 0.1 or abs(self.rotation_y) > 0.1:
                final_image = self.apply_3d_rotation_for_save(final_image)
            
            # Применяем плоскостной поворот (Z-ось) если нужно
            if abs(self.rotation_z) > 0.1:
                final_image = final_image.rotate(self.rotation_z, expand=True, fillcolor=(0, 0, 0))
            
            # Обрезаем изображение с учетом панорамирования
            final_image = self.apply_pan_for_save(final_image, int(base_width * supersample), int(base_height * supersample))
            
            # Восстанавливаем настройки генератора
            for key, value in current_settings.items():
                setattr(self.generator, key, value)
            
            return final_image
            
        except Exception as e:
            print(f"Ошибка создания высококачественного изображения: {e}")
            return self.current_image
    
    def apply_3d_rotation_for_save(self, image):
        """Применяет 3D-поворот для сохранения (аналог apply_3d_rotation)"""
        if abs(self.rotation_x) < 0.1 and abs(self.rotation_y) < 0.1:
            return image
            
        width, height = image.size
        
        # Ограничиваем углы для стабильности
        rx = max(-30, min(30, self.rotation_x))  
        ry = max(-30, min(30, self.rotation_y))
        
        # Простая имитация 3D через масштабирование и наклон
        y_factor = math.cos(math.radians(ry))  # Сжатие по ширине
        y_skew = math.sin(math.radians(ry)) * 0.3  # Наклон
        
        x_factor = math.cos(math.radians(rx))  # Сжатие по высоте
        x_skew = math.sin(math.radians(rx)) * 0.3  # Наклон
        
        # Новые размеры с учетом искажений
        new_width = int(width * abs(y_factor) + height * abs(y_skew) + 40)
        new_height = int(height * abs(x_factor) + width * abs(x_skew) + 40)
        
        # Создаем новое изображение
        result = Image.new('RGB', (new_width, new_height), (0, 0, 0))
        
        # Центры изображений
        old_cx, old_cy = width // 2, height // 2
        new_cx, new_cy = new_width // 2, new_height // 2
        
        # Применяем трансформацию к каждому пикселю
        for y in range(height):
            for x in range(width):
                pixel = image.getpixel((x, y))
                
                # Пропускаем черные пиксели
                if isinstance(pixel, tuple) and sum(pixel) < 10:
                    continue
                elif isinstance(pixel, int) and pixel < 10:
                    continue
                
                # Смещаем к центру
                rel_x = x - old_cx
                rel_y = y - old_cy
                
                # Применяем 3D-трансформацию
                new_x = rel_x * y_factor + rel_y * y_skew
                new_y = rel_y * x_factor + rel_x * x_skew
                
                # Возвращаем к абсолютным координатам
                final_x = int(new_x + new_cx)
                final_y = int(new_y + new_cy)
                
                # Проверяем границы и устанавливаем пиксель
                if 0 <= final_x < new_width and 0 <= final_y < new_height:
                    if isinstance(pixel, int):
                        result.putpixel((final_x, final_y), (pixel, pixel, pixel))
                    else:
                        result.putpixel((final_x, final_y), pixel)
        
        return result
    
    def apply_pan_for_save(self, image, target_width, target_height):
        """Применяет панорамирование для сохранения, обрезая изображение"""
        img_width, img_height = image.size
        
        # Масштабируем панорамирование пропорционально увеличению разрешения
        canvas_width = 800  # Размер canvas
        scale_factor = img_width / canvas_width if canvas_width > 0 else 1
        
        scaled_pan_x = int(self.pan_x * scale_factor)
        scaled_pan_y = int(self.pan_y * scale_factor)
        
        # Вычисляем область обрезки с учетом панорамирования
        center_x = img_width // 2 - scaled_pan_x
        center_y = img_height // 2 - scaled_pan_y
        
        # Определяем границы обрезки
        left = max(0, center_x - target_width // 2)
        top = max(0, center_y - target_height // 2)
        right = min(img_width, left + target_width)
        bottom = min(img_height, top + target_height)
        
        # Корректируем, если вышли за границы
        if right - left < target_width:
            if left == 0:
                right = min(img_width, target_width)
            elif right == img_width:
                left = max(0, img_width - target_width)
        
        if bottom - top < target_height:
            if top == 0:
                bottom = min(img_height, target_height)
            elif bottom == img_height:
                top = max(0, img_height - target_height)
        
        return image.crop((left, top, right, bottom))

def main():
    root = tk.Tk()
    app = TextGeneratorGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()