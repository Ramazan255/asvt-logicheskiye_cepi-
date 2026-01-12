import pygame
import sys
import random

# Инициализация Pygame
pygame.init()

# Константы
INITIAL_WIDTH, INITIAL_HEIGHT = 1200, 800
MIN_WIDTH, MIN_HEIGHT = 800, 600
GRID_SIZE = 30
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
LIGHT_GRAY = (240, 240, 240)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
DARK_GREEN = (0, 150, 0)
DARK_RED = (150, 0, 0)
LIGHT_BLUE = (173, 216, 230)
ORANGE = (255, 165, 0)
SCROLLBAR_WIDTH = 15
SCROLLBAR_MIN_LENGTH = 30

# Создание окна
screen = pygame.display.set_mode((INITIAL_WIDTH, INITIAL_HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Логические вентили - Продвинутый симулятор")
font = pygame.font.SysFont('Arial', 14)
small_font = pygame.font.SysFont('Arial', 10)
title_font = pygame.font.SysFont('Arial', 18, bold=True)


class ConnectionPoint:
    def __init__(self, gate, x, y, is_input=True, index=0):
        self.gate = gate
        self.x = x
        self.y = y
        self.is_input = is_input
        self.index = index
        self.connected_to = []  # Теперь может быть несколько соединений
        self.size = 4  # Размер квадратика

    def is_point_inside(self, x, y):
        return (self.x - self.size <= x <= self.x + self.size and 
                self.y - self.size <= y <= self.y + self.size)

    def draw(self, surface, value, offset_x, offset_y, scale):
        screen_x = int((self.x - offset_x) * scale)
        screen_y = int((self.y - offset_y) * scale)
        size = int(self.size * scale)
        
        # Черный квадратик вместо кружочка
        pygame.draw.rect(surface, BLACK, (screen_x - size, screen_y - size, size * 2, size * 2))
        
        # Внутренний цвет в зависимости от значения
        inner_color = GREEN if value else RED
        inner_size = max(1, int(size * 0.7))
        pygame.draw.rect(surface, inner_color, (screen_x - inner_size, screen_y - inner_size, inner_size * 2, inner_size * 2))

    def move(self, dx, dy):
        self.x += dx
        self.y += dy

    def add_connection(self, point):
        if point not in self.connected_to:
            self.connected_to.append(point)

    def remove_connection(self, point):
        if point in self.connected_to:
            self.connected_to.remove(point)


class Gate:
    def __init__(self, gate_type, x, y):
        self.type = gate_type
        self.x = x
        self.y = y
        self.width = 60
        self.height = 45
        self.dragging = False
        self.input_values = [0, 0] if gate_type != "NOT" else [0]
        self.output_value = 0
        self.name = f"{gate_type}_{random.randint(1000, 9999)}"

        # Создаем точки соединения
        self.input_points = []
        self.output_points = []
        self.create_connection_points()

    def create_connection_points(self):
        """Создает точки соединения в правильных позициях"""
        self.input_points.clear()
        self.output_points.clear()

        # Входные точки
        if self.type != "NOT":
            for i in range(2):
                input_y = self.y + (i + 1) * self.height // 3
                self.input_points.append(ConnectionPoint(self, self.x, input_y, True, i))
        else:
            input_y = self.y + self.height // 2
            self.input_points.append(ConnectionPoint(self, self.x, input_y, True, 0))

        # Выходная точка
        output_y = self.y + self.height // 2
        self.output_points.append(ConnectionPoint(self, self.x + self.width, output_y, False, 0))

    def draw(self, surface, offset_x, offset_y, scale):
        # Вычисляем экранные координаты
        screen_x = int((self.x - offset_x) * scale)
        screen_y = int((self.y - offset_y) * scale)
        screen_width = int(self.width * scale)
        screen_height = int(self.height * scale)

        # Рисуем вентиль в стандартной форме
        if self.type == "AND":
            self.draw_and_gate(surface, screen_x, screen_y, screen_width, screen_height)
        elif self.type == "OR":
            self.draw_or_gate(surface, screen_x, screen_y, screen_width, screen_height)
        elif self.type == "NOT":
            self.draw_not_gate(surface, screen_x, screen_y, screen_width, screen_height)
        elif self.type == "XOR":
            self.draw_xor_gate(surface, screen_x, screen_y, screen_width, screen_height)
        elif self.type == "NAND":
            self.draw_nand_gate(surface, screen_x, screen_y, screen_width, screen_height)
        elif self.type == "NOR":
            self.draw_nor_gate(surface, screen_x, screen_y, screen_width, screen_height)

        # Рисуем точки соединения
        for point in self.input_points:
            point.draw(surface, self.input_values[point.index] if point.index < len(self.input_values) else 0, offset_x,
                       offset_y, scale)

        for point in self.output_points:
            point.draw(surface, self.output_value, offset_x, offset_y, scale)

    def draw_and_gate(self, surface, x, y, width, height):
        # AND gate - прямоугольник с закругленной правой стороной
        border_radius = int(8 * (width / 60))
        pygame.draw.rect(surface, GREEN, (x, y, width, height), 0, border_radius)
        pygame.draw.rect(surface, BLACK, (x, y, width, height), max(1, int(width / 60)), border_radius)
        
        # Текст
        font_size = max(8, int(12 * (width / 60)))
        text_font = pygame.font.SysFont('Arial', font_size)
        text = text_font.render("AND", True, BLACK)
        surface.blit(text, (x + width // 2 - text.get_width() // 2,
                            y + height // 2 - text.get_height() // 2))

    def draw_or_gate(self, surface, x, y, width, height):
        # OR gate - форма как в учебниках (кривая линия)
        points = [
            (x, y),
            (x + width * 0.7, y),
            (x + width, y + height // 2),
            (x + width * 0.7, y + height),
            (x, y + height),
            (x + width * 0.3, y + height // 2)
        ]
        pygame.draw.polygon(surface, PURPLE, points)
        pygame.draw.polygon(surface, BLACK, points, max(1, int(width / 60)))
        
        # Текст
        font_size = max(8, int(12 * (width / 60)))
        text_font = pygame.font.SysFont('Arial', font_size)
        text = text_font.render("OR", True, BLACK)
        surface.blit(text, (x + width // 2 - text.get_width() // 2,
                            y + height // 2 - text.get_height() // 2))

    def draw_not_gate(self, surface, x, y, width, height):
        # NOT gate - треугольник с кружочком
        # Треугольник
        points = [
            (x, y),
            (x + width * 0.7, y + height // 2),
            (x, y + height)
        ]
        pygame.draw.polygon(surface, RED, points)
        pygame.draw.polygon(surface, BLACK, points, max(1, int(width / 60)))
        
        # Кружочек на выходе
        circle_radius = int(4 * (width / 60))
        circle_x = x + width * 0.7 + circle_radius * 2
        circle_y = y + height // 2
        pygame.draw.circle(surface, BLACK, (circle_x, circle_y), circle_radius)
        pygame.draw.circle(surface, RED, (circle_x, circle_y), circle_radius - max(1, int(width / 60)))
        
        # Текст
        font_size = max(8, int(12 * (width / 60)))
        text_font = pygame.font.SysFont('Arial', font_size)
        text = text_font.render("NOT", True, BLACK)
        surface.blit(text, (x + width * 0.3 - text.get_width() // 2,
                            y + height // 2 - text.get_height() // 2))

    def draw_xor_gate(self, surface, x, y, width, height):
        # XOR gate - как OR но с дополнительной кривой слева
        # Основная кривая
        main_points = [
            (x + width * 0.2, y),
            (x + width * 0.7, y),
            (x + width, y + height // 2),
            (x + width * 0.7, y + height),
            (x + width * 0.2, y + height),
            (x + width * 0.5, y + height // 2)
        ]
        pygame.draw.polygon(surface, YELLOW, main_points)
        pygame.draw.polygon(surface, BLACK, main_points, max(1, int(width / 60)))
        
        # Дополнительная кривая слева
        extra_points = [
            (x, y),
            (x + width * 0.2, y),
            (x + width * 0.5, y + height // 2),
            (x + width * 0.2, y + height),
            (x, y + height)
        ]
        pygame.draw.polygon(surface, YELLOW, extra_points)
        pygame.draw.polygon(surface, BLACK, extra_points, max(1, int(width / 60)))
        
        # Текст
        font_size = max(8, int(12 * (width / 60)))
        text_font = pygame.font.SysFont('Arial', font_size)
        text = text_font.render("XOR", True, BLACK)
        surface.blit(text, (x + width // 2 - text.get_width() // 2,
                            y + height // 2 - text.get_height() // 2))

    def draw_nand_gate(self, surface, x, y, width, height):
        # NAND gate - AND с кружочком на выходе
        border_radius = int(8 * (width / 60))
        pygame.draw.rect(surface, DARK_GREEN, (x, y, width * 0.7, height), 0, border_radius)
        pygame.draw.rect(surface, BLACK, (x, y, width * 0.7, height), max(1, int(width / 60)), border_radius)
        
        # Кружочек на выходе
        circle_radius = int(4 * (width / 60))
        circle_x = x + width * 0.7 + circle_radius * 2
        circle_y = y + height // 2
        pygame.draw.circle(surface, BLACK, (circle_x, circle_y), circle_radius)
        pygame.draw.circle(surface, DARK_GREEN, (circle_x, circle_y), circle_radius - max(1, int(width / 60)))
        
        # Текст
        font_size = max(8, int(12 * (width / 60)))
        text_font = pygame.font.SysFont('Arial', font_size)
        text = text_font.render("NAND", True, BLACK)
        surface.blit(text, (x + width * 0.35 - text.get_width() // 2,
                            y + height // 2 - text.get_height() // 2))

    def draw_nor_gate(self, surface, x, y, width, height):
        # NOR gate - OR с кружочком на выходе
        points = [
            (x, y),
            (x + width * 0.7, y),
            (x + width * 0.9, y + height // 2),
            (x + width * 0.7, y + height),
            (x, y + height),
            (x + width * 0.3, y + height // 2)
        ]
        pygame.draw.polygon(surface, (150, 0, 150), points)
        pygame.draw.polygon(surface, BLACK, points, max(1, int(width / 60)))
        
        # Кружочек на выходе
        circle_radius = int(4 * (width / 60))
        circle_x = x + width * 0.9 + circle_radius * 2
        circle_y = y + height // 2
        pygame.draw.circle(surface, BLACK, (circle_x, circle_y), circle_radius)
        pygame.draw.circle(surface, (150, 0, 150), (circle_x, circle_y), circle_radius - max(1, int(width / 60)))
        
        # Текст
        font_size = max(8, int(12 * (width / 60)))
        text_font = pygame.font.SysFont('Arial', font_size)
        text = text_font.render("NOR", True, BLACK)
        surface.blit(text, (x + width * 0.45 - text.get_width() // 2,
                            y + height // 2 - text.get_height() // 2))

    def is_point_inside(self, x, y, offset_x, offset_y, scale):
        screen_x = (self.x - offset_x) * scale
        screen_y = (self.y - offset_y) * scale
        screen_width = self.width * scale
        screen_height = self.height * scale
        return screen_x <= x <= screen_x + screen_width and screen_y <= y <= screen_y + screen_height

    def get_world_coords(self, screen_x, screen_y, offset_x, offset_y, scale):
        """Преобразует экранные координаты в мировые"""
        return screen_x / scale + offset_x, screen_y / scale + offset_y

    def find_connection_point_at(self, x, y, offset_x, offset_y, scale):
        world_x, world_y = self.get_world_coords(x, y, offset_x, offset_y, scale)

        # Проверяем выходные точки
        for point in self.output_points:
            if point.is_point_inside(world_x, world_y):
                return point

        # Проверяем входные точки
        for point in self.input_points:
            if point.is_point_inside(world_x, world_y):
                return point

        return None

    def move(self, dx, dy):
        """Перемещает вентиль и все его точки соединения"""
        self.x += dx
        self.y += dy

        # Перемещаем все точки соединения
        for point in self.input_points + self.output_points:
            point.move(dx, dy)

    def calculate_output(self):
        if self.type == "AND":
            self.output_value = 1 if all(self.input_values) else 0
        elif self.type == "OR":
            self.output_value = 1 if any(self.input_values) else 0
        elif self.type == "NOT":
            self.output_value = 0 if self.input_values[0] else 1
        elif self.type == "XOR":
            self.output_value = 1 if sum(self.input_values) == 1 else 0
        elif self.type == "NAND":
            self.output_value = 0 if all(self.input_values) else 1
        elif self.type == "NOR":
            self.output_value = 0 if any(self.input_values) else 1
        return self.output_value


class InputGate:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 50
        self.height = 35
        self.value = 0
        self.dragging = False

        # Только выходная точка
        self.output_points = []
        self.input_points = []
        self.create_connection_points()

    def create_connection_points(self):
        """Создает точки соединения"""
        self.output_points.clear()
        self.output_points.append(ConnectionPoint(self, self.x + self.width, self.y + self.height // 2, False, 0))

    def draw(self, surface, offset_x, offset_y, scale):
        screen_x = int((self.x - offset_x) * scale)
        screen_y = int((self.y - offset_y) * scale)
        screen_width = int(self.width * scale)
        screen_height = int(self.height * scale)

        color = GREEN if self.value else RED
        border_radius = int(5 * scale)
        pygame.draw.rect(surface, YELLOW, (screen_x, screen_y, screen_width, screen_height), 0, border_radius)
        pygame.draw.rect(surface, BLACK, (screen_x, screen_y, screen_width, screen_height), max(1, int(scale)),
                         border_radius)

        font_size = max(8, int(10 * scale))
        text_font = pygame.font.SysFont('Arial', font_size)
        text = text_font.render(f"In:{self.value}", True, BLACK)
        surface.blit(text, (screen_x + int(3 * scale), screen_y + screen_height // 2 - text.get_height() // 2))

        # Рисуем выходную точку
        for point in self.output_points:
            point.draw(surface, self.value, offset_x, offset_y, scale)

    def is_point_inside(self, x, y, offset_x, offset_y, scale):
        screen_x = (self.x - offset_x) * scale
        screen_y = (self.y - offset_y) * scale
        screen_width = self.width * scale
        screen_height = self.height * scale
        return screen_x <= x <= screen_x + screen_width and screen_y <= y <= screen_y + screen_height

    def get_world_coords(self, screen_x, screen_y, offset_x, offset_y, scale):
        """Преобразует экранные координаты в мировые"""
        return screen_x / scale + offset_x, screen_y / scale + offset_y

    def find_connection_point_at(self, x, y, offset_x, offset_y, scale):
        world_x, world_y = self.get_world_coords(x, y, offset_x, offset_y, scale)
        for point in self.output_points:
            if point.is_point_inside(world_x, world_y):
                return point
        return None

    def move(self, dx, dy):
        """Перемещает вентиль и все его точки соединения"""
        self.x += dx
        self.y += dy

        # Перемещаем все точки соединения
        for point in self.output_points:
            point.move(dx, dy)

    def set_value(self, value):
        self.value = value


class OutputGate:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 50
        self.height = 35
        self.value = 0
        self.dragging = False

        # Входная и выходная точки
        self.input_points = []
        self.output_points = []
        self.create_connection_points()

    def create_connection_points(self):
        """Создает точки соединения"""
        self.input_points.clear()
        self.output_points.clear()
        self.input_points.append(ConnectionPoint(self, self.x, self.y + self.height // 2, True, 0))
        self.output_points.append(ConnectionPoint(self, self.x + self.width, self.y + self.height // 2, False, 0))

    def draw(self, surface, offset_x, offset_y, scale):
        screen_x = int((self.x - offset_x) * scale)
        screen_y = int((self.y - offset_y) * scale)
        screen_width = int(self.width * scale)
        screen_height = int(self.height * scale)

        color = GREEN if self.value else RED
        border_radius = int(5 * scale)
        pygame.draw.rect(surface, color, (screen_x, screen_y, screen_width, screen_height), 0, border_radius)
        pygame.draw.rect(surface, BLACK, (screen_x, screen_y, screen_width, screen_height), max(1, int(scale)),
                         border_radius)

        font_size = max(8, int(10 * scale))
        text_font = pygame.font.SysFont('Arial', font_size)
        text = text_font.render(f"Out:{self.value}", True, BLACK)
        surface.blit(text, (screen_x + int(3 * scale), screen_y + screen_height // 2 - text.get_height() // 2))

        # Рисуем точки соединения
        for point in self.input_points:
            point.draw(surface, self.value, offset_x, offset_y, scale)
        for point in self.output_points:
            point.draw(surface, self.value, offset_x, offset_y, scale)

    def is_point_inside(self, x, y, offset_x, offset_y, scale):
        screen_x = (self.x - offset_x) * scale
        screen_y = (self.y - offset_y) * scale
        screen_width = self.width * scale
        screen_height = self.height * scale
        return screen_x <= x <= screen_x + screen_width and screen_y <= y <= screen_y + screen_height

    def get_world_coords(self, screen_x, screen_y, offset_x, offset_y, scale):
        """Преобразует экранные координаты в мировые"""
        return screen_x / scale + offset_x, screen_y / scale + offset_y

    def find_connection_point_at(self, x, y, offset_x, offset_y, scale):
        world_x, world_y = self.get_world_coords(x, y, offset_x, offset_y, scale)
        for point in self.input_points + self.output_points:
            if point.is_point_inside(world_x, world_y):
                return point
        return None

    def move(self, dx, dy):
        """Перемещает вентиль и все его точки соединения"""
        self.x += dx
        self.y += dy

        # Перемещаем все точки соединения
        for point in self.input_points + self.output_points:
            point.move(dx, dy)


class SevenSegmentDisplay:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 50
        self.height = 70
        self.value = 0
        self.dragging = False

        # Входная точка
        self.input_points = [ConnectionPoint(self, self.x, self.y + self.height // 2, True, 0)]
        self.output_points = []

    def draw(self, surface, offset_x, offset_y, scale):
        screen_x = int((self.x - offset_x) * scale)
        screen_y = int((self.y - offset_y) * scale)
        screen_width = int(self.width * scale)
        screen_height = int(self.height * scale)

        # Фон дисплея
        border_radius = int(5 * scale)
        pygame.draw.rect(surface, BLACK, (screen_x, screen_y, screen_width, screen_height), 0, border_radius)
        pygame.draw.rect(surface, (50, 50, 50), (screen_x + int(2 * scale), screen_y + int(2 * scale),
                                                 screen_width - int(4 * scale), screen_height - int(4 * scale)), 0,
                         int(3 * scale))

        # Цвет цифры в зависимости от значения
        digit_color = GREEN if self.value else RED

        # Сегменты 7-сегментного индикатора
        segment_width = max(2, int(3 * scale))
        segments = []

        if self.value == 1:
            # Для цифры 1 активны только сегменты b и c
            segments = ['b', 'c']
        else:
            # Для цифры 0 активны все сегменты кроме g
            segments = ['a', 'b', 'c', 'd', 'e', 'f']

        # Координаты сегментов (адаптированы под масштаб)
        segment_coords = {
            'a': [(screen_x + int(10 * scale), screen_y + int(8 * scale)),
                  (screen_x + screen_width - int(10 * scale), screen_y + int(8 * scale))],
            'b': [(screen_x + screen_width - int(8 * scale), screen_y + int(10 * scale)),
                  (screen_x + screen_width - int(8 * scale), screen_y + screen_height // 2 - int(3 * scale))],
            'c': [(screen_x + screen_width - int(8 * scale), screen_y + screen_height // 2 + int(3 * scale)),
                  (screen_x + screen_width - int(8 * scale), screen_y + screen_height - int(10 * scale))],
            'd': [(screen_x + int(10 * scale), screen_y + screen_height - int(8 * scale)),
                  (screen_x + screen_width - int(10 * scale), screen_y + screen_height - int(8 * scale))],
            'e': [(screen_x + int(8 * scale), screen_y + screen_height // 2 + int(3 * scale)),
                  (screen_x + int(8 * scale), screen_y + screen_height - int(10 * scale))],
            'f': [(screen_x + int(8 * scale), screen_y + int(10 * scale)),
                  (screen_x + int(8 * scale), screen_y + screen_height // 2 - int(3 * scale))],
            'g': [(screen_x + int(10 * scale), screen_y + screen_height // 2),
                  (screen_x + screen_width - int(10 * scale), screen_y + screen_height // 2)]
        }

        # Рисуем активные сегменты
        for segment in segments:
            if segment in segment_coords:
                start, end = segment_coords[segment]
                pygame.draw.line(surface, digit_color, start, end, segment_width)

        # Название
        font_size = max(8, int(10 * scale))
        text_font = pygame.font.SysFont('Arial', font_size)
        text = text_font.render("Display", True, WHITE)
        surface.blit(text, (screen_x + int(5 * scale), screen_y + screen_height - int(15 * scale)))

        # Рисуем входную точку
        for point in self.input_points:
            point.draw(surface, self.value, offset_x, offset_y, scale)

    def is_point_inside(self, x, y, offset_x, offset_y, scale):
        screen_x = (self.x - offset_x) * scale
        screen_y = (self.y - offset_y) * scale
        screen_width = self.width * scale
        screen_height = self.height * scale
        return screen_x <= x <= screen_x + screen_width and screen_y <= y <= screen_y + screen_height

    def get_world_coords(self, screen_x, screen_y, offset_x, offset_y, scale):
        """Преобразует экранные координаты в мировые"""
        return screen_x / scale + offset_x, screen_y / scale + offset_y

    def find_connection_point_at(self, x, y, offset_x, offset_y, scale):
        world_x, world_y = self.get_world_coords(x, y, offset_x, offset_y, scale)
        for point in self.input_points:
            if point.is_point_inside(world_x, world_y):
                return point
        return None

    def move(self, dx, dy):
        """Перемещает дисплей и все его точки соединения"""
        self.x += dx
        self.y += dy

        # Перемещаем все точки соединения
        for point in self.input_points:
            point.move(dx, dy)


class Wire:
    def __init__(self, start_point, end_point):
        self.start_point = start_point
        self.end_point = end_point
        self.start_point.add_connection(end_point)
        self.end_point.add_connection(start_point)

    def draw(self, surface, offset_x, offset_y, scale):
        start_screen_x = int((self.start_point.x - offset_x) * scale)
        start_screen_y = int((self.start_point.y - offset_y) * scale)
        end_screen_x = int((self.end_point.x - offset_x) * scale)
        end_screen_y = int((self.end_point.y - offset_y) * scale)

        color = GREEN if self.get_value() else RED
        line_width = max(2, int(3 * scale))
        pygame.draw.line(surface, color, (start_screen_x, start_screen_y),
                         (end_screen_x, end_screen_y), line_width)

    def is_point_near(self, x, y, offset_x, offset_y, scale, threshold=8):
        """Проверяет, находится ли точка рядом с проводом"""
        start_screen_x = (self.start_point.x - offset_x) * scale
        start_screen_y = (self.start_point.y - offset_y) * scale
        end_screen_x = (self.end_point.x - offset_x) * scale
        end_screen_y = (self.end_point.y - offset_y) * scale

        # Вычисляем расстояние от точки до отрезка
        A = x - start_screen_x
        B = y - start_screen_y
        C = end_screen_x - start_screen_x
        D = end_screen_y - start_screen_y

        dot = A * C + B * D
        len_sq = C * C + D * D

        if len_sq == 0:
            return False

        param = dot / len_sq

        if param < 0:
            xx, yy = start_screen_x, start_screen_y
        elif param > 1:
            xx, yy = end_screen_x, end_screen_y
        else:
            xx = start_screen_x + param * C
            yy = start_screen_y + param * D

        dx = x - xx
        dy = y - yy
        return (dx * dx + dy * dy) <= (threshold * scale) ** 2

    def get_value(self):
        # Получаем значение от начальной точки
        if hasattr(self.start_point.gate, 'value'):  # InputGate
            return self.start_point.gate.value
        elif hasattr(self.start_point.gate, 'output_value'):  # Gate
            return self.start_point.gate.output_value
        return 0


class Scrollbar:
    def __init__(self, orientation, x, y, length, thickness):
        self.orientation = orientation  # 'horizontal' or 'vertical'
        self.x = x
        self.y = y
        self.length = length
        self.thickness = thickness
        self.thumb_pos = 0
        self.thumb_length = 0
        self.dragging = False

    def update(self, content_size, viewport_size, offset):
        """Обновляет положение и размер ползунка"""
        if content_size <= viewport_size:
            self.thumb_length = self.length
            self.thumb_pos = 0
        else:
            self.thumb_length = max(SCROLLBAR_MIN_LENGTH, int(self.length * viewport_size / content_size))
            max_thumb_pos = self.length - self.thumb_length
            self.thumb_pos = int(max_thumb_pos * offset / (content_size - viewport_size))

    def draw(self, surface):
        """Рисует ползунок"""
        # Фон ползунка
        pygame.draw.rect(surface, LIGHT_GRAY, (self.x, self.y,
                                               self.length if self.orientation == 'horizontal' else self.thickness,
                                               self.thickness if self.orientation == 'horizontal' else self.length))

        # Ползунок
        if self.orientation == 'horizontal':
            thumb_rect = (self.x + self.thumb_pos, self.y, self.thumb_length, self.thickness)
        else:
            thumb_rect = (self.x, self.y + self.thumb_pos, self.thickness, self.thumb_length)

        pygame.draw.rect(surface, GRAY, thumb_rect)
        pygame.draw.rect(surface, BLACK, thumb_rect, 1)

    def is_point_inside_thumb(self, x, y):
        """Проверяет, находится ли точка внутри ползунка"""
        if self.orientation == 'horizontal':
            return (self.x + self.thumb_pos <= x <= self.x + self.thumb_pos + self.thumb_length and
                    self.y <= y <= self.y + self.thickness)
        else:
            return (self.x <= x <= self.x + self.thickness and
                    self.y + self.thumb_pos <= y <= self.y + self.thumb_pos + self.thumb_length)

    def get_scroll_position(self, content_size, viewport_size, mouse_pos):
        """Возвращает позицию прокрутки на основе позиции мыши"""
        if self.orientation == 'horizontal':
            relative_pos = mouse_pos - self.x - self.thumb_length / 2
            max_pos = self.length - self.thumb_length
            return (relative_pos / max_pos) * (content_size - viewport_size)
        else:
            relative_pos = mouse_pos - self.y - self.thumb_length / 2
            max_pos = self.length - self.thumb_length
            return (relative_pos / max_pos) * (content_size - viewport_size)


class ScrollableArea:
    def __init__(self, width, height, panel_height):
        self.world_width = 5000  # Большое виртуальное пространство
        self.world_height = 5000
        self.offset_x = 0
        self.offset_y = 0
        self.scale = 1.0
        self.min_scale = 0.3
        self.max_scale = 3.0
        self.screen_width = width
        self.screen_height = height - panel_height
        self.panel_height = panel_height

        # Создаем ползунки
        self.h_scrollbar = Scrollbar('horizontal', 0, height - panel_height - SCROLLBAR_WIDTH, width - SCROLLBAR_WIDTH,
                                     SCROLLBAR_WIDTH)
        self.v_scrollbar = Scrollbar('vertical', width - SCROLLBAR_WIDTH, 0, height - panel_height - SCROLLBAR_WIDTH,
                                     SCROLLBAR_WIDTH)

    def update_screen_size(self, width, height):
        self.screen_width = width
        self.screen_height = height - self.panel_height

        # Обновляем размеры ползунков
        self.h_scrollbar.x = 0
        self.h_scrollbar.y = height - self.panel_height - SCROLLBAR_WIDTH
        self.h_scrollbar.length = width - SCROLLBAR_WIDTH

        self.v_scrollbar.x = width - SCROLLBAR_WIDTH
        self.v_scrollbar.y = 0
        self.v_scrollbar.length = height - self.panel_height - SCROLLBAR_WIDTH

        # Обновляем ползунки
        self.update_scrollbars()

    def update_scrollbars(self):
        """Обновляет положение и размер ползунков"""
        visible_width = self.screen_width / self.scale
        visible_height = self.screen_height / self.scale

        self.h_scrollbar.update(self.world_width, visible_width, self.offset_x)
        self.v_scrollbar.update(self.world_height, visible_height, self.offset_y)

    def screen_to_world(self, screen_x, screen_y):
        """Преобразует экранные координаты в мировые"""
        return screen_x / self.scale + self.offset_x, screen_y / self.scale + self.offset_y

    def world_to_screen(self, world_x, world_y):
        """Преобразует мировые координаты в экранные"""
        return (world_x - self.offset_x) * self.scale, (world_y - self.offset_y) * self.scale

    def zoom(self, factor, center_x, center_y):
        """Масштабирование относительно центра"""
        old_scale = self.scale
        self.scale = max(self.min_scale, min(self.max_scale, self.scale * factor))

        # Корректируем смещение для масштабирования относительно центра
        world_center_x, world_center_y = self.screen_to_world(center_x, center_y)
        self.offset_x = world_center_x - center_x / self.scale
        self.offset_y = world_center_y - center_y / self.scale

        # Обновляем ползунки
        self.update_scrollbars()

    def scroll(self, dx, dy):
        """Прокрутка"""
        self.offset_x += dx / self.scale
        self.offset_y += dy / self.scale

        # Ограничиваем прокрутку границами мира
        visible_width = self.screen_width / self.scale
        visible_height = self.screen_height / self.scale
        self.offset_x = max(0, min(self.world_width - visible_width, self.offset_x))
        self.offset_y = max(0, min(self.world_height - visible_height, self.offset_y))

        # Обновляем ползунки
        self.update_scrollbars()

    def scroll_to(self, x, y):
        """Прокрутка к указанным координатам"""
        visible_width = self.screen_width / self.scale
        visible_height = self.screen_height / self.scale
        self.offset_x = max(0, min(self.world_width - visible_width, x))
        self.offset_y = max(0, min(self.world_height - visible_height, y))
        self.update_scrollbars()

    def handle_scrollbar_click(self, x, y):
        """Обрабатывает клик по ползункам"""
        if self.h_scrollbar.is_point_inside_thumb(x, y):
            self.h_scrollbar.dragging = True
            return True
        elif self.v_scrollbar.is_point_inside_thumb(x, y):
            self.v_scrollbar.dragging = True
            return True
        return False

    def handle_scrollbar_drag(self, x, y):
        """Обрабатывает перетаскивание ползунков"""
        if self.h_scrollbar.dragging:
            visible_width = self.screen_width / self.scale
            new_offset = self.h_scrollbar.get_scroll_position(self.world_width, visible_width, x)
            self.offset_x = max(0, min(self.world_width - visible_width, new_offset))
            self.update_scrollbars()
            return True
        elif self.v_scrollbar.dragging:
            visible_height = self.screen_height / self.scale
            new_offset = self.v_scrollbar.get_scroll_position(self.world_height, visible_height, y)
            self.offset_y = max(0, min(self.world_height - visible_height, new_offset))
            self.update_scrollbars()
            return True
        return False

    def stop_scrollbar_drag(self):
        """Останавливает перетаскивание ползунков"""
        self.h_scrollbar.dragging = False
        self.v_scrollbar.dragging = False

    def draw_scrollbars(self, surface):
        """Рисует ползунки"""
        self.h_scrollbar.draw(surface)
        self.v_scrollbar.draw(surface)


class InputGateDialog:
    def __init__(self, x, y, input_gate):
        self.x = x
        self.y = y
        self.width = 200
        self.height = 120
        self.input_gate = input_gate
        self.visible = True

        # Кнопки
        self.set_0_button = pygame.Rect(x + 20, y + 50, 70, 30)
        self.set_1_button = pygame.Rect(x + 110, y + 50, 70, 30)
        self.delete_button = pygame.Rect(x + 50, y + 85, 100, 25)

    def draw(self, surface):
        if not self.visible:
            return

        # Фон диалога
        pygame.draw.rect(surface, LIGHT_GRAY, (self.x, self.y, self.width, self.height))
        pygame.draw.rect(surface, BLACK, (self.x, self.y, self.width, self.height), 2)

        # Заголовок
        title = title_font.render("Настройка входа", True, BLACK)
        surface.blit(title, (self.x + self.width // 2 - title.get_width() // 2, self.y + 10))

        # Текущее значение
        value_text = font.render(f"Текущее значение: {self.input_gate.value}", True, BLACK)
        surface.blit(value_text, (self.x + self.width // 2 - value_text.get_width() // 2, self.y + 30))

        # Кнопки установки значения
        pygame.draw.rect(surface, RED, self.set_0_button, 0, 5)
        pygame.draw.rect(surface, BLACK, self.set_0_button, 1, 5)
        set_0_text = font.render("Установить 0", True, WHITE)
        surface.blit(set_0_text, (self.set_0_button.x + self.set_0_button.width // 2 - set_0_text.get_width() // 2,
                                  self.set_0_button.y + self.set_0_button.height // 2 - set_0_text.get_height() // 2))

        pygame.draw.rect(surface, GREEN, self.set_1_button, 0, 5)
        pygame.draw.rect(surface, BLACK, self.set_1_button, 1, 5)
        set_1_text = font.render("Установить 1", True, WHITE)
        surface.blit(set_1_text, (self.set_1_button.x + self.set_1_button.width // 2 - set_1_text.get_width() // 2,
                                  self.set_1_button.y + self.set_1_button.height // 2 - set_1_text.get_height() // 2))

        # Кнопка удаления
        pygame.draw.rect(surface, (255, 150, 150), self.delete_button, 0, 5)
        pygame.draw.rect(surface, BLACK, self.delete_button, 1, 5)
        delete_text = small_font.render("Удалить элемент", True, BLACK)
        surface.blit(delete_text, (self.delete_button.x + self.delete_button.width // 2 - delete_text.get_width() // 2,
                                   self.delete_button.y + self.delete_button.height // 2 - delete_text.get_height() // 2))

    def is_point_inside(self, x, y):
        return self.x <= x <= self.x + self.width and self.y <= y <= self.y + self.height

    def handle_click(self, x, y):
        if self.set_0_button.collidepoint(x, y):
            self.input_gate.set_value(0)
            return "value_changed"
        elif self.set_1_button.collidepoint(x, y):
            self.input_gate.set_value(1)
            return "value_changed"
        elif self.delete_button.collidepoint(x, y):
            return "delete"
        return "cancel"


class DeleteConfirmationDialog:
    def __init__(self, x, y, element_type, element_name):
        self.x = x
        self.y = y
        self.width = 250
        self.height = 100
        self.element_type = element_type
        self.element_name = element_name
        self.visible = True

        # Кнопки
        self.delete_button = pygame.Rect(x + 30, y + 60, 80, 30)
        self.cancel_button = pygame.Rect(x + 140, y + 60, 80, 30)

    def draw(self, surface):
        if not self.visible:
            return

        # Фон диалога
        pygame.draw.rect(surface, LIGHT_GRAY, (self.x, self.y, self.width, self.height))
        pygame.draw.rect(surface, BLACK, (self.x, self.y, self.width, self.height), 2)

        # Текст подтверждения
        text1 = font.render(f"Удалить {self.element_type}?", True, BLACK)
        text2 = font.render(f"{self.element_name}", True, BLACK)
        surface.blit(text1, (self.x + self.width // 2 - text1.get_width() // 2, self.y + 15))
        surface.blit(text2, (self.x + self.width // 2 - text2.get_width() // 2, self.y + 35))

        # Кнопка удаления
        pygame.draw.rect(surface, (255, 100, 100), self.delete_button, 0, 5)
        pygame.draw.rect(surface, BLACK, self.delete_button, 1, 5)
        delete_text = font.render("Удалить", True, WHITE)
        surface.blit(delete_text, (self.delete_button.x + self.delete_button.width // 2 - delete_text.get_width() // 2,
                                   self.delete_button.y + self.delete_button.height // 2 - delete_text.get_height() // 2))

        # Кнопка отмены
        pygame.draw.rect(surface, GRAY, self.cancel_button, 0, 5)
        pygame.draw.rect(surface, BLACK, self.cancel_button, 1, 5)
        cancel_text = font.render("Отмена", True, BLACK)
        surface.blit(cancel_text, (self.cancel_button.x + self.cancel_button.width // 2 - cancel_text.get_width() // 2,
                                   self.cancel_button.y + self.cancel_button.height // 2 - cancel_text.get_height() // 2))

    def is_point_inside(self, x, y):
        return self.x <= x <= self.x + self.width and self.y <= y <= self.y + self.height

    def handle_click(self, x, y):
        if self.delete_button.collidepoint(x, y):
            return "delete"
        elif self.cancel_button.collidepoint(x, y):
            return "cancel"
        return "cancel"


class LogicCircuit:
    def __init__(self, scroll_area):
        self.gates = []
        self.input_gates = []
        self.output_gates = []
        self.displays = []
        self.wires = []
        self.temp_wire_start = None
        self.selected_gate = None
        self.active_dialog = None
        self.scroll_area = scroll_area

    def add_gate(self, gate_type, x, y):
        new_gate = Gate(gate_type, x, y)
        self.gates.append(new_gate)
        return new_gate

    def add_input(self, x, y):
        new_input = InputGate(x, y)
        self.input_gates.append(new_input)
        return new_input

    def add_output(self, x, y):
        new_output = OutputGate(x, y)
        self.output_gates.append(new_output)
        return new_output

    def add_display(self, x, y):
        new_display = SevenSegmentDisplay(x, y)
        self.displays.append(new_display)
        return new_display

    def remove_gate(self, gate):
        # Удаляем все соединения, связанные с этим вентилем
        wires_to_remove = []
        for wire in self.wires:
            if (wire.start_point.gate == gate or
                    wire.end_point.gate == gate):
                wires_to_remove.append(wire)

        for wire in wires_to_remove:
            self.remove_wire(wire)

        # Удаляем вентиль из соответствующего списка
        if gate in self.gates:
            self.gates.remove(gate)
        elif gate in self.input_gates:
            self.input_gates.remove(gate)
        elif gate in self.output_gates:
            self.output_gates.remove(gate)
        elif gate in self.displays:
            self.displays.remove(gate)

    def remove_wire(self, wire):
        # Удаляем ссылки на соединения
        wire.start_point.remove_connection(wire.end_point)
        wire.end_point.remove_connection(wire.start_point)
        self.wires.remove(wire)

    def start_wire_connection(self, start_point):
        self.temp_wire_start = start_point

    def complete_wire_connection(self, end_point):
        if self.temp_wire_start and end_point:
            # Проверяем, что соединяем выход с входом
            if (self.temp_wire_start.is_input and not end_point.is_input) or \
                    (not self.temp_wire_start.is_input and end_point.is_input):

                # Проверяем, что не соединяем один и тот же вентиль
                if self.temp_wire_start.gate != end_point.gate:
                    # Создаем провод
                    if self.temp_wire_start.is_input:
                        # Если начальная точка - вход, меняем местами
                        new_wire = Wire(end_point, self.temp_wire_start)
                    else:
                        new_wire = Wire(self.temp_wire_start, end_point)
                    self.wires.append(new_wire)

        self.temp_wire_start = None

    def find_gate_at(self, x, y):
        # Проверяем все типы вентилей
        for gate in self.gates + self.input_gates + self.output_gates + self.displays:
            if gate.is_point_inside(x, y, self.scroll_area.offset_x, self.scroll_area.offset_y, self.scroll_area.scale):
                return gate
        return None

    def find_connection_point_at(self, x, y):
        # Проверяем все вентили на наличие точки соединения в указанных координатах
        for gate in self.gates + self.input_gates + self.output_gates + self.displays:
            point = gate.find_connection_point_at(x, y, self.scroll_area.offset_x, self.scroll_area.offset_y,
                                                  self.scroll_area.scale)
            if point:
                return point
        return None

    def find_wire_at(self, x, y):
        for wire in self.wires:
            if wire.is_point_near(x, y, self.scroll_area.offset_x, self.scroll_area.offset_y, self.scroll_area.scale):
                return wire
        return None

    def calculate_circuit(self):
        # Сначала сбрасываем все значения
        for gate in self.gates:
            gate.input_values = [0, 0] if gate.type != "NOT" else [0]

        # Устанавливаем значения от входных вентилей
        for input_gate in self.input_gates:
            for wire in self.wires:
                if wire.start_point.gate == input_gate:
                    # Передаем значение от входного вентиля
                    end_gate = wire.end_point.gate
                    if hasattr(end_gate, 'input_values'):
                        if wire.end_point.index < len(end_gate.input_values):
                            end_gate.input_values[wire.end_point.index] = input_gate.value

        # Вычисляем выходные значения для всех вентилей
        changed = True
        iterations = 0
        while changed and iterations < 100:  # Защита от бесконечного цикла
            changed = False
            iterations += 1

            for gate in self.gates:
                old_output = gate.output_value
                gate.calculate_output()

                if gate.output_value != old_output:
                    changed = True

                # Передаем значение по проводам
                for wire in self.wires:
                    if wire.start_point.gate == gate:
                        end_gate = wire.end_point.gate
                        if hasattr(end_gate, 'input_values'):
                            if wire.end_point.index < len(end_gate.input_values):
                                end_gate.input_values[wire.end_point.index] = gate.output_value

        # Устанавливаем значения для выходных вентилей и дисплеев
        for output_gate in self.output_gates:
            for wire in self.wires:
                if wire.end_point.gate == output_gate:
                    output_gate.value = wire.get_value()

        for display in self.displays:
            for wire in self.wires:
                if wire.end_point.gate == display:
                    display.value = wire.get_value()

    def draw(self, surface):
        # Рисуем сетку
        self.draw_grid(surface)

        # Рисуем провода
        for wire in self.wires:
            wire.draw(surface, self.scroll_area.offset_x, self.scroll_area.offset_y, self.scroll_area.scale)

        # Рисуем временный провод (если есть)
        if self.temp_wire_start:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            start_screen_x = int((self.temp_wire_start.x - self.scroll_area.offset_x) * self.scroll_area.scale)
            start_screen_y = int((self.temp_wire_start.y - self.scroll_area.offset_y) * self.scroll_area.scale)
            pygame.draw.line(surface, BLUE, (start_screen_x, start_screen_y), (mouse_x, mouse_y), 2)

        # Рисуем вентили
        for gate in self.gates:
            gate.draw(surface, self.scroll_area.offset_x, self.scroll_area.offset_y, self.scroll_area.scale)

        for input_gate in self.input_gates:
            input_gate.draw(surface, self.scroll_area.offset_x, self.scroll_area.offset_y, self.scroll_area.scale)

        for output_gate in self.output_gates:
            output_gate.draw(surface, self.scroll_area.offset_x, self.scroll_area.offset_y, self.scroll_area.scale)

        for display in self.displays:
            display.draw(surface, self.scroll_area.offset_x, self.scroll_area.offset_y, self.scroll_area.scale)

        # Рисуем активный диалог (если есть)
        if self.active_dialog:
            self.active_dialog.draw(surface)

    def draw_grid(self, surface):
        # Рисуем сетку только если масштаб достаточно большой
        if self.scroll_area.scale > 0.5:
            grid_size = int(GRID_SIZE * self.scroll_area.scale)
            start_x = int((-self.scroll_area.offset_x * self.scroll_area.scale) % grid_size) - grid_size
            start_y = int((-self.scroll_area.offset_y * self.scroll_area.scale) % grid_size) - grid_size

            for x in range(start_x, surface.get_width() + grid_size, grid_size):
                pygame.draw.line(surface, LIGHT_GRAY, (x, 0), (x, surface.get_height()))

            for y in range(start_y, surface.get_height() + grid_size, grid_size):
                pygame.draw.line(surface, LIGHT_GRAY, (0, y), (surface.get_width(), y))

    def clear_all(self):
        self.gates.clear()
        self.input_gates.clear()
        self.output_gates.clear()
        self.displays.clear()
        self.wires.clear()
        self.temp_wire_start = None
        self.selected_gate = None
        self.active_dialog = None

    def generate_dynamic_truth_table(self):
        # Собираем все элементы для отображения в таблице
        all_elements = self.input_gates + self.gates + self.output_gates + self.displays
        
        if not all_elements:
            return [], []

        # Заголовки таблицы - имена элементов
        headers = []
        for element in all_elements:
            if hasattr(element, 'type'):
                headers.append(element.type)
            elif isinstance(element, InputGate):
                headers.append("Input")
            elif isinstance(element, OutputGate):
                headers.append("Output")
            elif isinstance(element, SevenSegmentDisplay):
                headers.append("Display")

        # Получаем текущие значения всех элементов
        row = []
        for element in all_elements:
            if hasattr(element, 'output_value'):
                row.append(element.output_value)
            elif hasattr(element, 'value'):
                row.append(element.value)
            else:
                row.append(0)

        return headers, [row]


def draw_dynamic_truth_table(surface, headers, rows, x, y, max_width=800):
    if not headers or not rows:
        return

    # Параметры таблицы
    cell_padding = 5
    cell_height = 25
    header_height = 30

    # Максимальное количество столбцов в строке
    max_cols_per_row = 20
    
    # Разбиваем заголовки на несколько строк если нужно
    header_chunks = [headers[i:i + max_cols_per_row] for i in range(0, len(headers), max_cols_per_row)]
    row_chunks = []
    for row in rows:
        row_chunks.append([row[i:i + max_cols_per_row] for i in range(0, len(row), max_cols_per_row)])

    # Вычисляем ширину столбцов (сжимаемся при увеличении количества)
    num_cols = min(max_cols_per_row, len(headers))
    col_width = min(100, (max_width - 20) // num_cols)
    
    # Вычисляем общие размеры для одной строки таблицы
    table_width = num_cols * col_width
    single_row_height = header_height + cell_height
    
    # Рисуем каждую строку таблицы
    for chunk_idx, header_chunk in enumerate(header_chunks):
        current_y = y + chunk_idx * single_row_height
        
        # Рисуем фон таблицы для этой строки
        current_width = len(header_chunk) * col_width
        pygame.draw.rect(surface, WHITE, (x, current_y, current_width, single_row_height))
        pygame.draw.rect(surface, BLACK, (x, current_y, current_width, single_row_height), 1)

        # Рисуем заголовки для этой строки
        for i, header in enumerate(header_chunk):
            header_x = x + i * col_width
            pygame.draw.rect(surface, LIGHT_BLUE, (header_x, current_y, col_width, header_height))
            pygame.draw.rect(surface, BLACK, (header_x, current_y, col_width, header_height), 1)

            header_text = small_font.render(header, True, BLACK)
            surface.blit(header_text, (header_x + col_width // 2 - header_text.get_width() // 2,
                                       current_y + header_height // 2 - header_text.get_height() // 2))

        # Рисуем значения для этой строки
        for row in rows:
            row_chunk = row_chunks[rows.index(row)][chunk_idx] if chunk_idx < len(row_chunks[rows.index(row)]) else []
            for i, value in enumerate(row_chunk):
                cell_x = x + i * col_width
                cell_y = current_y + header_height

                # Чередуем цвет фона для четных/нечетных строк
                bg_color = WHITE if chunk_idx % 2 == 0 else LIGHT_GRAY
                pygame.draw.rect(surface, bg_color, (cell_x, cell_y, col_width, cell_height))
                pygame.draw.rect(surface, BLACK, (cell_x, cell_y, col_width, cell_height), 1)

                # Отображаем значение
                value_text = small_font.render(str(value), True, BLACK)
                surface.blit(value_text, (cell_x + col_width // 2 - value_text.get_width() // 2,
                                          cell_y + cell_height // 2 - value_text.get_height() // 2))


def main():
    global screen  # Объявляем screen как глобальную переменную

    clock = pygame.time.Clock()

    # Создаем скроллируемую область
    panel_height = 80
    scroll_area = ScrollableArea(INITIAL_WIDTH, INITIAL_HEIGHT, panel_height)
    circuit = LogicCircuit(scroll_area)

    # Панель инструментов
    gate_types = ["AND", "OR", "NOT", "XOR", "NAND", "NOR", "INPUT", "OUTPUT", "DISPLAY"]
    tool_rects = []
    for i, gate_type in enumerate(gate_types):
        tool_rects.append(pygame.Rect(10 + i * 80, INITIAL_HEIGHT - panel_height + 10, 70, 35))

    # Кнопка очистки (справа в панели)
    clear_button = pygame.Rect(INITIAL_WIDTH - 130, INITIAL_HEIGHT - panel_height + 10, 120, 35)

    running = True
    selected_tool = None
    drag_start_x, drag_start_y = 0, 0
    scrolling = False
    scroll_start_x, scroll_start_y = 0, 0

    # Переменные для масштабирования
    ctrl_pressed = False

    while running:
        current_width, current_height = screen.get_size()
        scroll_area.update_screen_size(current_width, current_height)

        # Обновляем позиции элементов интерфейса
        for i, rect in enumerate(tool_rects):
            rect.y = current_height - panel_height + 10
        clear_button.y = current_height - panel_height + 10
        clear_button.x = current_width - 130

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.VIDEORESIZE:
                # Обрабатываем изменение размера окна
                new_width, new_height = event.size
                screen = pygame.display.set_mode((max(MIN_WIDTH, new_width), max(MIN_HEIGHT, new_height)),
                                                 pygame.RESIZABLE)

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LCTRL or event.key == pygame.K_RCTRL:
                    ctrl_pressed = True

            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_LCTRL or event.key == pygame.K_RCTRL:
                    ctrl_pressed = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos

                # Проверяем клик по ползункам
                if scroll_area.handle_scrollbar_click(x, y):
                    continue

                # Проверяем, кликнули ли мы в области панели инструментов
                if y > current_height - panel_height:
                    # Проверяем кнопку очистки
                    if clear_button.collidepoint(x, y):
                        circuit.clear_all()
                        continue

                    # Проверяем панель инструментов
                    for i, rect in enumerate(tool_rects):
                        if rect.collidepoint(x, y):
                            selected_tool = gate_types[i]
                            break
                    continue

                # Проверяем активный диалог (если он открыт)
                if circuit.active_dialog and circuit.active_dialog.visible:
                    if circuit.active_dialog.is_point_inside(x, y):
                        result = circuit.active_dialog.handle_click(x, y)
                        if result == "delete":
                            if hasattr(circuit.active_dialog, 'input_gate'):
                                circuit.remove_gate(circuit.active_dialog.input_gate)
                            elif hasattr(circuit.active_dialog, 'gate_to_delete'):
                                circuit.remove_gate(circuit.active_dialog.gate_to_delete)
                            elif hasattr(circuit.active_dialog, 'wire_to_delete'):
                                circuit.remove_wire(circuit.active_dialog.wire_to_delete)
                            circuit.active_dialog = None
                        elif result in ["value_changed", "cancel"]:
                            circuit.active_dialog = None
                    else:
                        circuit.active_dialog = None
                    continue

                if event.button == 1:  # Левая кнопка
                    # Проверяем точку соединения
                    connection_point = circuit.find_connection_point_at(x, y)
                    if connection_point:
                        # Теперь можно создавать несколько соединений из одной точки
                        circuit.start_wire_connection(connection_point)
                    else:
                        # Проверяем провод для удаления
                        wire = circuit.find_wire_at(x, y)
                        if wire:
                            circuit.active_dialog = DeleteConfirmationDialog(x, y, "провод", "Соединение")
                            circuit.active_dialog.wire_to_delete = wire
                        else:
                            # Проверяем вентиль для перетаскивания
                            gate = circuit.find_gate_at(x, y)
                            if gate:
                                gate.dragging = True
                                circuit.selected_gate = gate
                                # Сохраняем мировые координаты для корректного перемещения
                                world_x, world_y = scroll_area.screen_to_world(x, y)
                                drag_start_x = gate.x - world_x
                                drag_start_y = gate.y - world_y
                            else:
                                # Начинаем прокрутку
                                scrolling = True
                                scroll_start_x, scroll_start_y = x, y

                elif event.button == 3:  # Правая кнопка
                    # Проверяем вентиль
                    gate = circuit.find_gate_at(x, y)
                    if gate:
                        if isinstance(gate, InputGate):
                            # Для InputGate - расширенный диалог с установкой значения и удалением
                            circuit.active_dialog = InputGateDialog(x, y, gate)
                        else:
                            # Для других элементов - диалог удаления
                            gate_name = f"{gate.type} вентиль" if hasattr(gate, 'type') else "Элемент"
                            circuit.active_dialog = DeleteConfirmationDialog(x, y, "элемент", gate_name)
                            circuit.active_dialog.gate_to_delete = gate
                    else:
                        # Проверяем провод для удаления
                        wire = circuit.find_wire_at(x, y)
                        if wire:
                            circuit.active_dialog = DeleteConfirmationDialog(x, y, "провод", "Соединение")
                            circuit.active_dialog.wire_to_delete = wire
                        else:
                            # Добавляем новый элемент по ПКМ на пустой области
                            world_x, world_y = scroll_area.screen_to_world(x, y)
                            if selected_tool and selected_tool in ["AND", "OR", "NOT", "XOR", "NAND", "NOR"]:
                                circuit.add_gate(selected_tool, world_x, world_y)
                            elif selected_tool == "INPUT":
                                circuit.add_input(world_x, world_y)
                            elif selected_tool == "OUTPUT":
                                circuit.add_output(world_x, world_y)
                            elif selected_tool == "DISPLAY":
                                circuit.add_display(world_x, world_y)

                elif event.button == 4 and ctrl_pressed:  # Колесико вверх + Ctrl
                    scroll_area.zoom(1.1, x, y)
                elif event.button == 5 and ctrl_pressed:  # Колесико вниз + Ctrl
                    scroll_area.zoom(0.9, x, y)
                elif event.button == 4:  # Колесико вверх
                    scroll_area.scroll(0, 50)
                elif event.button == 5:  # Колесико вниз
                    scroll_area.scroll(0, -50)

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    # Завершаем создание провода
                    if circuit.temp_wire_start:
                        world_x, world_y = scroll_area.screen_to_world(event.pos[0], event.pos[1])
                        end_point = circuit.find_connection_point_at(event.pos[0], event.pos[1])
                        circuit.complete_wire_connection(end_point)

                    # Сбрасываем перетаскивание и прокрутку
                    for gate in circuit.gates + circuit.input_gates + circuit.output_gates + circuit.displays:
                        if hasattr(gate, 'dragging'):
                            gate.dragging = False
                    circuit.selected_gate = None
                    scrolling = False
                    scroll_area.stop_scrollbar_drag()

            elif event.type == pygame.MOUSEMOTION:
                # Обрабатываем перетаскивание ползунков
                if scroll_area.handle_scrollbar_drag(event.pos[0], event.pos[1]):
                    continue

                if scrolling:
                    # Прокрутка
                    dx = event.pos[0] - scroll_start_x
                    dy = event.pos[1] - scroll_start_y
                    scroll_area.scroll(-dx, -dy)
                    scroll_start_x, scroll_start_y = event.pos

                # Перетаскивание вентилей
                elif circuit.selected_gate and hasattr(circuit.selected_gate,
                                                       'dragging') and circuit.selected_gate.dragging:
                    world_x, world_y = scroll_area.screen_to_world(event.pos[0], event.pos[1])
                    dx = world_x + drag_start_x - circuit.selected_gate.x
                    dy = world_y + drag_start_y - circuit.selected_gate.y
                    circuit.selected_gate.move(dx, dy)

        # Очистка экрана
        screen.fill(WHITE)

        # Создаем поверхность для отрисовки рабочей области
        work_surface = pygame.Surface((scroll_area.screen_width, scroll_area.screen_height))
        work_surface.fill(WHITE)

        # Вычисляем схему
        circuit.calculate_circuit()

        # Рисуем схему на рабочей поверхности
        circuit.draw(work_surface)

        # Отображаем рабочую поверхность на экране
        screen.blit(work_surface, (0, 0))

        # Рисуем ползунки
        scroll_area.draw_scrollbars(screen)

        # Рисуем панель инструментов
        panel_surface = pygame.Surface((current_width, panel_height))
        panel_surface.fill(LIGHT_GRAY)

        # Рисуем кнопку очистки
        pygame.draw.rect(panel_surface, (255, 100, 100),
                         (clear_button.x, clear_button.y - (current_height - panel_height), clear_button.width,
                          clear_button.height), 0, 5)
        pygame.draw.rect(panel_surface, BLACK,
                         (clear_button.x, clear_button.y - (current_height - panel_height), clear_button.width,
                          clear_button.height), 2, 5)
        clear_text = font.render("Очистить поле", True, WHITE)
        panel_surface.blit(clear_text, (clear_button.x + clear_button.width // 2 - clear_text.get_width() // 2,
                                        clear_button.y - (
                                                    current_height - panel_height) + clear_button.height // 2 - clear_text.get_height() // 2))

        # Рисуем инструменты на панели
        for i, rect in enumerate(tool_rects):
            color = (200, 200, 255) if selected_tool == gate_types[i] else (230, 230, 230)
            pygame.draw.rect(panel_surface, color,
                             (rect.x, rect.y - (current_height - panel_height), rect.width, rect.height))
            pygame.draw.rect(panel_surface, BLACK,
                             (rect.x, rect.y - (current_height - panel_height), rect.width, rect.height), 1, 5)
            text = small_font.render(gate_types[i], True, BLACK)
            panel_surface.blit(text, (rect.x + rect.width // 2 - text.get_width() // 2,
                                      rect.y - (
                                                  current_height - panel_height) + rect.height // 2 - text.get_height() // 2))

        # Отображаем панель на экране
        screen.blit(panel_surface, (0, current_height - panel_height))

        # Генерируем и рисуем динамическую таблицу истинности
        headers, rows = circuit.generate_dynamic_truth_table()
        draw_dynamic_truth_table(screen, headers, rows, current_width - 850, 50, max_width=800)

        # Инструкция
        instructions = [
            "ЛКМ: создать соединение/перетащить элемент",
            "ЛКМ+перетаскивание пустого поля: прокрутка",
            "ПКМ: контекстное меню/добавить элемент",
            "Ctrl+Колесико: масштабирование",
            "Колесико: вертикальная прокрутка",
            "Ползунки: точная прокрутка"
        ]

        for i, instruction in enumerate(instructions):
            text = small_font.render(instruction, True, BLACK)
            screen.blit(text, (10, 10 + i * 18))

        # Отображаем информацию о масштабе
        scale_text = small_font.render(f"Масштаб: {scroll_area.scale:.1f}x", True, BLACK)
        screen.blit(scale_text, (10, current_height - panel_height - 25))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
