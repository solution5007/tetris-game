import pygame
import random

CELL_SIZE = 30
COLS = 10
ROWS = 20
SCREEN_WIDTH = COLS * CELL_SIZE
SCREEN_HEIGHT = ROWS * CELL_SIZE

SHAPES = [
    [[0, 0], [1, 0], [0, 1], [1, 1]],  # O
    [[0, 0], [1, 0], [2, 0], [3, 0]],  # I  
    [[0, 0], [1, 0], [2, 0], [2, 1]],  # L
    [[0, 0], [1, 0], [2, 0], [0, 1]],  # J
    [[0, 0], [1, 0], [1, 1], [2, 1]],  # Z
    [[1, 0], [0, 1], [1, 1], [2, 1]],  # T
    [[0, 1], [1, 1], [1, 0], [2, 0]]   # S
]

COLORS = [
    (255, 255, 0),   # Yellow - O
    (0, 255, 255),   # Cyan - I
    (255, 165, 0),   # Orange - L
    (0, 0, 255),     # Blue - J
    (255, 0, 0),     # Red - Z
    (128, 0, 128),   # Purple - T
    (0, 255, 0)      # Green - S
]

class Piece:
    def __init__(self):
        self.shape_index = random.randint(0, len(SHAPES) - 1)
        self.blocks = SHAPES[self.shape_index][:]
        self.color = COLORS[self.shape_index]
        self.x = COLS // 2 - 1
        self.y = 0
    
    def get_absolute_blocks(self):
        """Возвращает абсолютные координаты блоков"""
        return [[self.x + bx, self.y + by] for bx, by in self.blocks]
    
    def rotate(self):
        """Простое вращение - поворот на 90 градусов"""
        rotated = [[-block[1], block[0]] for block in self.blocks]
        return rotated
    
    def draw(self, screen):
        for bx, by in self.blocks:
            rect = pygame.Rect(
                (self.x + bx) * CELL_SIZE,
                (self.y + by) * CELL_SIZE,
                CELL_SIZE, CELL_SIZE
            )
            pygame.draw.rect(screen, self.color, rect)
            pygame.draw.rect(screen, (255, 255, 255), rect, 1)

class Tetris:
    def __init__(self):
        self.grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]
        self.colors = [[None for _ in range(COLS)] for _ in range(ROWS)]
        self.current_piece = Piece()
        self.game_over = False
        self.score = 0
        self.fall_counter = 0
        self.fall_speed = 20  # чем меньше, тем быстрее
    
    def is_valid_position(self, piece, x, y, blocks=None):
        """Проверяет можно ли разместить фигуру в позиции (x, y)"""
        if blocks is None:
            blocks = piece.blocks
        
        for bx, by in blocks:
            px, py = x + bx, y + by
            if px < 0 or px >= COLS or py >= ROWS:
                return False
            if py >= 0 and self.grid[py][px]:
                return False
        return True
    
    def lock_piece(self):
        """Фиксирует фигуру на поле"""
        for bx, by in self.current_piece.blocks:
            px, py = self.current_piece.x + bx, self.current_piece.y + by
            if py >= 0:  # Игнорируем блоки выше поля
                self.grid[py][px] = 1
                self.colors[py][px] = self.current_piece.color
        
        self.clear_lines()
        self.current_piece = Piece()
        
        # Проверка Game Over
        if not self.is_valid_position(self.current_piece, self.current_piece.x, self.current_piece.y):
            self.game_over = True
    
    def clear_lines(self):
        """Очищает заполненные линии"""
        lines_cleared = 0
        for y in range(ROWS - 1, -1, -1):
            if all(self.grid[y]):
                # Удаляем линию
                for y2 in range(y, 0, -1):
                    self.grid[y2] = self.grid[y2 - 1][:]
                    self.colors[y2] = self.colors[y2 - 1][:]
                self.grid[0] = [0] * COLS
                self.colors[0] = [None] * COLS
                lines_cleared += 1
        
        # Простая система очков
        if lines_cleared == 1:
            self.score += 100
        elif lines_cleared == 2:
            self.score += 300
        elif lines_cleared == 3:
            self.score += 500
        elif lines_cleared == 4:
            self.score += 800  # Tetris!
    
    def move(self, dx, dy):
        """Двигает текущую фигуру"""
        new_x = self.current_piece.x + dx
        new_y = self.current_piece.y + dy
        
        if self.is_valid_position(self.current_piece, new_x, new_y):
            self.current_piece.x = new_x
            self.current_piece.y = new_y
            return True
        return False
    
    def rotate(self):
        """Вращает фигуру"""
        rotated_blocks = self.current_piece.rotate()
        if self.is_valid_position(self.current_piece, self.current_piece.x, self.current_piece.y, rotated_blocks):
            self.current_piece.blocks = rotated_blocks
    
    def update(self):
        """Обновляет игру - автоматическое падение"""
        self.fall_counter += 1
        if self.fall_counter >= self.fall_speed:
            self.fall_counter = 0
            if not self.move(0, 1):
                self.lock_piece()
    
    def drop(self):
        """Быстро опускает фигуру"""
        while self.move(0, 1):
            pass
        self.lock_piece()
    
    def draw(self, screen):
        """Отрисовывает игру"""
        # Фон поля
        screen.fill((0, 0, 0))
        for y in range(ROWS):
            for x in range(COLS):
                rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(screen, (30, 30, 30), rect)
                pygame.draw.rect(screen, (50, 50, 50), rect, 1)
        
        # Зафиксированные блоки
        for y in range(ROWS):
            for x in range(COLS):
                if self.grid[y][x]:
                    rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                    pygame.draw.rect(screen, self.colors[y][x], rect)
                    pygame.draw.rect(screen, (255, 255, 255), rect, 1)
        
        # Текущая фигура
        self.current_piece.draw(screen)
        
        # Счет
        font = pygame.font.Font(None, 36)
        score_text = font.render(f"Score: {self.score}", True, (255, 255, 255))
        screen.blit(score_text, (10, 10))
        
        # Game Over
        if self.game_over:
            font = pygame.font.Font(None, 48)
            game_over_text = font.render("GAME OVER", True, (255, 0, 0))
            screen.blit(game_over_text, (SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 - 24))


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Simple Tetris")
    clock = pygame.time.Clock()
    
    game = Tetris()
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if not game.game_over and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    game.move(-1, 0)
                elif event.key == pygame.K_RIGHT:
                    game.move(1, 0)
                elif event.key == pygame.K_DOWN:
                    game.move(0, 1)
                elif event.key == pygame.K_UP:
                    game.rotate()
                elif event.key == pygame.K_SPACE:
                    game.drop()
                elif event.key == pygame.K_r:  # Рестарт
                    game = Tetris()
        
        if not game.game_over:
            game.update()
        
        game.draw(screen)
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()





if __name__ == "__main__":
    main()