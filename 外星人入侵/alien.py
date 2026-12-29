import random
from pathlib import Path

import pygame
from pygame.sprite import Sprite

IMAGE_DIR = Path(__file__).parent / 'images'

# 图片只从磁盘加载一次，之后复用
_alien_image = None
_alien_tough_image = None


def _load_alien_image():
    global _alien_image
    if _alien_image is None:
        _alien_image = pygame.image.load(IMAGE_DIR / 'alien.bmp')
    return _alien_image


def _load_alien_tough_image():
    global _alien_tough_image
    if _alien_tough_image is None:
        _alien_tough_image = pygame.image.load(IMAGE_DIR / 'alien_tough.bmp')
    return _alien_tough_image


class Alien(Sprite):
    """表示单个外星人的类：从屏幕顶部进入，一边下落一边左右漂移

    tough=True 时为厚血外星人：需要 2 次击中才能击毁，分值更高。
    """

    def __init__(self, ai_game, tough=False):
        """初始化外星人，并把它放在屏幕顶部上方的随机位置"""
        super().__init__()
        self.ai_game = ai_game
        self.settings = ai_game.settings

        # 普通外星人 1 点血，厚血外星人 2 点血
        self.tough = tough
        self.max_hp = 2 if tough else 1
        self.hp = self.max_hp

        # 加载外星人图像并设置其 rect 属性（按种类选图片）
        self.image = (_load_alien_tough_image() if tough
                      else _load_alien_image())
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
