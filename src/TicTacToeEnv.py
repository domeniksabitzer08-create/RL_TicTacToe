from dataclasses import dataclass
import pygame
import math

from networkx.algorithms.bipartite import color
from sympy import print_tree


### VECTOR CLASS ###
@dataclass(frozen=True)
class Vector2D:
        x: float
        y: float
        def to_tuple(self):
            return self.x, self.y

        def __add__(self, other):
            # Vector + Vector
            if isinstance(other, Vector2D):
                return Vector2D(self.x + other.x, self.y + other.y)
            elif isinstance(other, (int, float)):
                return Vector2D(self.x + other, self.y + other)
            else:
                return NotImplemented
        def __sub__(self, other):
            # Vector - Vector
            if isinstance(other, Vector2D):
                return Vector2D(self.x - other.x, self.y - other.y)
            else:
                return NotImplemented
        def __mul__(self, other):
            if isinstance(other, (int, float)):
                # Vector * Number
                return Vector2D(self.x * other, self.y * other)
            else:
                return NotImplemented
        def __truediv__(self, other):
            # Vector / Number
            if isinstance(other, (int, float)):
                return Vector2D(self.x / other, self.y / other)
            else:
                return NotImplemented
        def __eq__(self, other):
            if isinstance(other, Vector2D):
                return self.x == other.x and self.y == other.y
            else:
                return NotImplemented
        def magnitude(self):
            return math.sqrt(self.x * self.x + self.y * self.y)


class TicTacToeEnv:
    def __init__(self, render : bool = True, user_plays : bool = False):
        # Overall
        self.render = render
        self.game_running = True
        # Design
        self.screen_size = (800, 800)
        self.line_thickness = 10
        self.cell_size = 150
        self.grid_start_pos = Vector2D(100, 25)
        self.line_color = (255,255,255)
        self.tile_padding = 20
        self.circle_color = (0,0,255)
        self.cross_color = (255,0,0)
        self.tile_thickness = 13
        # Instantiate screen
        self.screen = pygame.display.set_mode(self.screen_size)
        # User plays
        self.user_plays = user_plays
        self.player_is_cross = True
        # Gameplay
        self.tiles_list = [0] * 9
        self.cross_turn = True
        self.cross_tile = 1
        self.circle_tile = -1


    def start(self):
        self.update()

    def update(self):
        while self.game_running:
            self.rendering()
            self.two_player_mode()
            self.handle_user_input()


    def two_player_mode(self):
        action = self.handle_user_input()
        idx = self.get_position_from_action(self, action)
        if idx != -1:
            self.set_value(1 if self.cross_turn else -1 , idx)


    def step(self, action):
        return

    def set_value(self, value: int, position: int):
        """
        set the value on the given position on the grid.
        X = 1
        O = -1
        if the field is already occupied, nothing happens. Else the other symbol is on the turn.
        """
        if self.tiles_list[position] == 0:
            self.tiles_list[position] = value
            self.cross_turn = not self.cross_turn

    def get_value_from_action(self, action: list):
        for num in action:
            if num != 0:
                value = num
        if value is None:
            return
        pos = action.index(value)
        self.set_value(value, pos)

    def handle_user_input(self) -> list:
        """Returns the action on the given Input"""
        action = [0] * 9
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.game_running = False
            if event.type == pygame.KEYDOWN:
                number_pressed = -1

                if event.key == pygame.K_1:
                    number_pressed = 0
                elif event.key == pygame.K_2:
                    number_pressed = 1
                elif event.key == pygame.K_3:
                    number_pressed = 2
                elif event.key == pygame.K_4:
                    number_pressed = 3
                elif event.key == pygame.K_5:
                    number_pressed = 4
                elif event.key == pygame.K_6:
                    number_pressed = 5
                elif event.key == pygame.K_7:
                    number_pressed = 6
                elif event.key == pygame.K_8:
                    number_pressed = 7
                elif event.key == pygame.K_9:
                    number_pressed = 8
                else:
                    return action
                action[number_pressed] = 1
                return action
        return action

    @staticmethod
    def get_position_from_action(self, action):
        try:
            return action.index(1)
        except ValueError:
            return -1


    ### ---RENDERING--- ###

    def rendering(self):
        self.render_grid()
        self.render_symbols()

    def render_symbols(self):
        for i in range(len(self.tiles_list)):
            if self.tiles_list[i] == self.cross_tile:
                pos = self.index_to_grid_pos(i)
                self.draw_cross(int(pos.x), int(pos.y))
            elif self.tiles_list[i] == self.circle_tile:
                pos = self.index_to_grid_pos(i)
                self.draw_circle(int(pos.x), int(pos.y))


    def render_grid(self):
        # render vertical lines
        for i in range(4):
            self.render_vertical_line(Vector2D(self.grid_start_pos.x + i * self.cell_size , self.grid_start_pos.y))
        for i in range(4):
            self.render_horizontal_line(Vector2D(self.grid_start_pos.x  , self.grid_start_pos.y + i * self.cell_size))
        pygame.display.update()

    def render_vertical_line(self, line_pos: Vector2D):
        line = pygame.Rect(line_pos.x, line_pos.y, self.line_thickness, self.cell_size*3)
        pygame.draw.rect(self.screen, self.line_color, line)

    def render_horizontal_line(self, line_pos: Vector2D):
        line = pygame.Rect(line_pos.x, line_pos.y, self.cell_size*3 + self.line_thickness, self.line_thickness)
        pygame.draw.rect(self.screen, self.line_color, line)

    def draw_circle(self, row : int, column : int):
        screen_pos = self.grid_to_screen_pos(row, column)
        pygame.draw.circle(self.screen, self.circle_color, (screen_pos + self.line_thickness/2).to_tuple() , self.cell_size/2 - self.tile_padding, width=self.tile_thickness )

    def draw_cross(self, row : int, column : int):
        line_pos = self.grid_to_screen_pos(row, column)
        start_pos = (
            line_pos.x - self.cell_size / 2 + self.tile_padding + self.line_thickness, line_pos.y - self.cell_size / 2 + self.tile_padding + self.line_thickness)
        end_pos = (
            line_pos.x + self.cell_size / 2 - self.tile_padding, line_pos.y + self.cell_size / 2 - self.tile_padding)
        pygame.draw.line(self.screen, self.cross_color, start_pos, end_pos, width=self.tile_thickness)
        start_pos = (
            line_pos.x - self.cell_size / 2 + self.tile_padding + self.line_thickness , line_pos.y + self.cell_size / 2 - self.tile_padding )
        end_pos = (
            line_pos.x + self.cell_size / 2 - self.tile_padding , line_pos.y - self.cell_size / 2 + self.tile_padding + self.line_thickness)
        pygame.draw.line(self.screen, self.cross_color, start_pos, end_pos, width=self.tile_thickness)

    def grid_to_screen_pos(self, row: int, column: int):
        world_pos = self.grid_start_pos + Vector2D(self.cell_size/2 + self.cell_size * column,self.cell_size/2 + self.cell_size * row )
        return world_pos

    def index_to_grid_pos(self, idx: int) -> Vector2D:
        row = idx // 3
        colum = idx % 3
        return Vector2D(row, colum)



