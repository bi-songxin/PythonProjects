from pathlib import Path

import pygame
from pygame.sprite import Sprite

IMAGE_DIR = Path(__file__).parent / 'images'

# 图片只从磁盘加载一次，之后复用
_ship_image = None


def _load_ship_image():
    global _ship_image
    if _ship_image is None:
        _ship_image = pygame.image.load(IMAGE_DIR / 'ship.bmp')
    return _ship_image


class Ship(Sprite):
    """管理飞船的类"""

    def __init__(self, ai_game):
        """初始化飞船并设置其初始位置"""
        super().__init__()
        self.ai_game = ai_game
        self.settings = ai_game.settings

        # 加载飞船图像并获取其外接矩形
        self.image = _load_ship_image()
        self.rect = self.image.get_rect()

        # 移动标志（飞船一开始不移动）
        self.moving_right = False
        self.moving_left = False
        self.moving_up = False
        self.moving_down = False

        # 每艘新飞船都放在屏幕底部的中央
        self.center_ship()

    @property
    def screen(self):
        # 切换全屏 / 窗口后屏幕对象会变化，所以每次都从游戏实例里取
        return self.ai_game.screen

    def update(self):
        """根据移动标志调整飞船的位置（只能在屏幕底部的活动区内移动）"""
        screen_rect = self.screen.get_rect()
        if self.moving_right:
            self.x += self.settings.ship_speed
        if self.moving_left:
            self.x -= self.settings.ship_speed
        if self.moving_up:
            self.y -= self.settings.ship_speed
        if self.moving_down:
            self.y += self.settings.ship_speed

        # 左右限制在屏幕内，允许正好贴住左右边缘
        self.x = max(0.0, min(self.x, screen_rect.width - self.rect.width))
        # 上下限制在屏幕底部的活动区（占屏幕高度的 ship_zone_ratio）
        zone_height = max(self.rect.height,
                          screen_rect.height * self.settings.ship_zone_ratio)
        min_y = screen_rect.height - zone_height
        max_y = screen_rect.height - self.rect.height
        self.y = max(float(min_y), min(self.y, float(max_y)))
        self.rect.x = self.x
        self.rect.y = self.y

    def blitme(self):
        """在指定位置绘制飞船"""
        self.screen.blit(self.image, self.rect)

    def center_ship(self):
        """将飞船放在屏幕底部的中央"""
        self.rect.midbottom = self.screen.get_rect().midbottom
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
