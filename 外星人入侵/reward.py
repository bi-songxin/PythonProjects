import random

import pygame
from pygame.sprite import Sprite


class Reward(Sprite):
    """被击毁的外星人掉落的升级奖励，飞船接到后生效

    种类：
        speed  (S) —— 飞船速度 +10%
        thick  (W) —— 子弹加粗 +10% / +15% / +20%
        bullet (A) —— 同时子弹数累加 +1 / +3 / +5 / +10
    """

    KINDS = ('speed', 'thick', 'bullet')
    COLORS = {
        'speed': (0, 150, 255),
        'thick': (255, 140, 0),
        'bullet': (170, 60, 220),
    }
    LABELS = {
        'speed': 'S',
        'thick': 'W',
        'bullet': 'A',
    }
    SIZE = 30

    _images = {}
    _font = None

    @classmethod
    def _get_image(cls, kind):
        """按种类生成并缓存奖励图标"""
        if kind not in cls._images:
            if cls._font is None:
                cls._font = pygame.font.SysFont(None, 28)
            surf = pygame.Surface((cls.SIZE, cls.SIZE), pygame.SRCALPHA)
            center = (cls.SIZE // 2, cls.SIZE // 2)
            pygame.draw.circle(surf, (255, 255, 255), center, cls.SIZE // 2)
            pygame.draw.circle(surf, cls.COLORS[kind], center,
                               cls.SIZE // 2 - 3)
            label = cls._font.render(cls.LABELS[kind], True, (255, 255, 255))
            surf.blit(label, label.get_rect(center=center))
            cls._images[kind] = surf
        return cls._images[kind]

    def __init__(self, ai_game, center):
        """在指定位置创建一个随机种类的奖励"""
        super().__init__()
        self.ai_game = ai_game
        self.settings = ai_game.settings

        self.kind = random.choice(self.KINDS)
        if self.kind == 'speed':
            self.amount = self.settings.speed_reward_bonus
        elif self.kind == 'thick':
            self.amount = random.choice(self.settings.thick_reward_bonuses)
        else:
            self.amount = random.choice(self.settings.bullet_reward_bonuses)

        self.image = self._get_image(self.kind)
        self.rect = self.image.get_rect(center=center)

        # 存储浮点纵坐标，下落更平滑
        self.y = float(self.rect.y)

    def update(self):
        """向下掉落"""
        self.y += self.settings.reward_speed
        self.rect.y = self.y
