import pygame.font
from pygame.sprite import Group

from ship import Ship


class Scoreboard:
    """显示得分信息的类"""

    def __init__(self, ai_game):
        """初始化显示得分涉及的属性"""
        self.ai_game = ai_game
        self.settings = ai_game.settings
        self.stats = ai_game.stats

        # 显示得分信息时使用的字体设置
        self.text_color = (30, 30, 30)
        self.font = pygame.font.SysFont(None, 48)
        self.small_font = pygame.font.SysFont(None, 26)

        # 拾取奖励时的提示文字
        self.toast_image = None
        self.toast_rect = None
        self.toast_until = 0

        # 准备包含得分、最高分、等级和余下飞船的图像
        self.prep_images()

    def prep_images(self):
        """重新读取屏幕并准备所有记分图像"""
        self.screen = self.ai_game.screen
        self.screen_rect = self.screen.get_rect()
        self.prep_score()
        self.prep_high_score()
        self.prep_level()
        self.prep_ships()
        self.prep_upgrades()
        if self.toast_image is not None:
            self._place_toast()

    def prep_upgrades(self):
        """准备升级状态（SPEED/BULLET/AMMO 三行竖排，屏幕最左侧、垂直居中）"""
        speed_pct = round(
            (self.settings.ship_speed / self.settings.base_ship_speed - 1)
            * 100)
        width_px = max(1, round(
            self.settings.bullet_width *
            (1 + self.settings.bullet_width_bonus)))
        width_pct = round(self.settings.bullet_width_bonus * 100)
        lines = [
            f"SPEED +{speed_pct}%",
            f"BULLET {width_px}px (+{width_pct}%)",
            f"AMMO {self.settings.bullets_allowed}",
        ]
        # 每行独立渲染成图像，从下往上排：SPEED、BULLET、AMMO
        self.upgrades_rows = []
        line_images = [self.small_font.render(
            line, True, self.text_color, self.settings.bg_color)
            for line in lines]
        total_h = sum(img.get_height() for img in line_images) + 8 * 2
        top = self.screen_rect.centery - total_h // 2
        for img in line_images:
            rect = img.get_rect()
            rect.left = 20
            rect.top = top
            self.upgrades_rows.append((img, rect))
            top += rect.height + 8

    def show_back_layer(self):
        """绘制升级状态、得分、最高分和等级
        （在飞船、子弹、外星人之前绘制，位于最底层，会被它们覆盖）"""
        for image, rect in self.upgrades_rows:
            self.screen.blit(image, rect)
        self.screen.blit(self.score_image, self.score_rect)
        self.screen.blit(self.high_score_image, self.high_score_rect)
        self.screen.blit(self.level_image, self.level_rect)

    def show_toast(self, msg, duration=1000):
        """短暂显示一条提示（例如接到奖励后）"""
        self.toast_image = self.font.render(
            msg, True, (200, 60, 0), self.settings.bg_color)
        self._place_toast()
        self.toast_until = pygame.time.get_ticks() + duration

    def _place_toast(self):
        self.toast_rect = self.toast_image.get_rect()
        self.toast_rect.centerx = self.screen_rect.centerx
        self.toast_rect.top = 90

    def prep_score(self):
        """将得分渲染为图像"""
        rounded_score = round(self.stats.score, -1)
        score_str = f"{rounded_score:,}"
        self.score_image = self.font.render(score_str, True, self.text_color,
                                            self.settings.bg_color)

        # 在屏幕右上角显示得分
        self.score_rect = self.score_image.get_rect()
        self.score_rect.right = self.screen_rect.right - 20
        self.score_rect.top = 20

    def prep_high_score(self):
        """将最高分渲染为图像"""
        high_score = round(self.stats.high_score, -1)
        high_score_str = f"{high_score:,}"
        self.high_score_image = self.font.render(
            high_score_str, True, self.text_color, self.settings.bg_color)

        # 将最高分放在屏幕顶部的中央
        self.high_score_rect = self.high_score_image.get_rect()
        self.high_score_rect.centerx = self.screen_rect.centerx
        self.high_score_rect.top = self.score_rect.top

    def prep_level(self):
        """将等级渲染为图像"""
        level_str = str(self.stats.level)
        self.level_image = self.font.render(level_str, True, self.text_color,
                                            self.settings.bg_color)

        # 将等级放在得分下方
        self.level_rect = self.level_image.get_rect()
        self.level_rect.right = self.score_rect.right
        self.level_rect.top = self.score_rect.bottom + 10

    def prep_ships(self):
        """显示还余下多少艘飞船"""
        self.ships = Group()
        for ship_number in range(self.stats.ships_left):
            ship = Ship(self.ai_game)
            ship.rect.x = 10 + ship_number * ship.rect.width
            ship.rect.y = 10
            self.ships.add(ship)

    def check_high_score(self):
        """检查是否诞生了新的最高分"""
        if self.stats.score > self.stats.high_score:
            self.stats.high_score = self.stats.score
            self.prep_high_score()

    def show_score(self):
        """在屏幕上显示余下的飞船数和拾取提示（位于顶层）"""
        self.ships.draw(self.screen)

        # 拾取奖励后的短暂提示
        if (self.toast_image is not None and
                pygame.time.get_ticks() < self.toast_until):
            self.screen.blit(self.toast_image, self.toast_rect)
