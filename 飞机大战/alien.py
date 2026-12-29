import random
from pathlib import Path

import pygame
from pygame.sprite import Sprite

IMAGE_DIR = Path(__file__).parent / 'images'


class Alien(Sprite):
    """表示单个外星人的类：从屏幕顶部进入，一边下落一边左右漂移"""

    def __init__(self, ai_game):
        """初始化外星人，并把它放在屏幕顶部上方的随机位置"""
        super().__init__()
        self.ai_game = ai_game
        self.settings = ai_game.settings

        # 加载外星人图像并设置其 rect 属性
        self.image = pygame.image.load(IMAGE_DIR / 'alien.bmp')
        self.rect = self.image.get_rect()

        # 在屏幕宽度范围内随机选一个横坐标，从屏幕上方滑入
        screen_rect = ai_game.screen.get_rect()
        self.rect.x = random.randint(0, screen_rect.width - self.rect.width)
        self.rect.bottom = 0

        # 存储外星人的精确位置
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

        # 每个外星人有自己的漂移速度和方向
        self.drift = random.uniform(-1, 1) * self.settings.alien_drift

    def update(self):
        """向下移动外星人，撞到左右边缘时反向漂移"""
        screen_width = self.ai_game.screen.get_rect().width
        self.y += self.settings.alien_speed
        self.x += self.drift

        if self.x <= 0 or self.x + self.rect.width >= screen_width:
            self.drift = -self.drift
            self.x = max(0, min(self.x, screen_width - self.rect.width))

        self.rect.x = self.x
        self.rect.y = self.y
