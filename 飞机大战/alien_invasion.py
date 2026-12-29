import sys
from time import sleep

import pygame

from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard
from button import Button
from ship import Ship
from bullet import Bullet
from alien import Alien


class AlienInvasion:
    """管理游戏资源和行为的类"""

    def __init__(self):
        """初始化游戏并创建游戏资源"""
        pygame.init()
        self.clock = pygame.time.Clock()
        self.settings = Settings()

        self._make_screen()
        pygame.display.set_caption("Alien Invasion")

        # 创建一个用于存储游戏统计信息的实例，并创建记分牌
        self.stats = GameStats(self)
        self.sb = Scoreboard(self)

        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()

        # 每一波陆续生成外星人的状态
        self.aliens_to_spawn = 0
        self.last_spawn = 0
        self.wave_pending = False
        self.wave_ready_time = 0

        # 游戏启动后处于非活动状态
        self.game_active = False

        # 创建 Play 按钮
        self.play_button = Button(self, "Play")

    def _make_screen(self):
        """根据设置创建全屏或窗口"""
        if self.settings.fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            # 窗口模式保留标题栏，因此自带关闭 / 最小化 / 缩放按钮；
            # RESIZABLE 让绿色按钮可以进入原生全屏（按钮仍可访问）
            self.screen = pygame.display.set_mode(
                (self.settings.window_width, self.settings.window_height),
                pygame.RESIZABLE)
        self.settings.screen_width, self.settings.screen_height = \
            self.screen.get_size()

    def _toggle_fullscreen(self):
        """在全屏和窗口模式之间切换"""
        self.settings.fullscreen = not self.settings.fullscreen
        self._make_screen()
        self.play_button.center()
        self.ship.center_ship()
        self.sb.prep_images()

    def _on_resize(self):
        """窗口尺寸变化后更新尺寸并重新布局各元素"""
        self.settings.screen_width, self.settings.screen_height = \
            self.screen.get_size()
        self.play_button.center()
        self.ship.center_ship()
        self.sb.prep_images()

    def run_game(self):
        """开始游戏的主循环"""
        while True:
            self._check_events()

            if self.game_active:
                self.ship.update()
                self._update_bullets()
                self._update_aliens()
                self._update_wave()

            self._update_screen()
            self.clock.tick(60)

    def _check_events(self):
        """响应按键和鼠标事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit_game()
            elif event.type == pygame.KEYDOWN:
                self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                self._check_play_button(mouse_pos)
            elif event.type in (pygame.WINDOWRESIZED, pygame.VIDEORESIZE):
                self._on_resize()

    def _check_play_button(self, mouse_pos):
        """在玩家单击 Play 按钮时开始新游戏"""
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)
        if button_clicked and not self.game_active:
            self.settings.initialize_dynamic_settings()
            self._start_game()

    def _start_game(self):
        """重置统计信息并开始游戏"""
        self.stats.reset_stats()
        self.sb.prep_images()
        self.game_active = True

        self.bullets.empty()
        self.aliens.empty()
        self.ship.center_ship()

        self._start_wave()

        # 隐藏鼠标光标
        pygame.mouse.set_visible(False)

    def _start_wave(self):
        """开始生成新一波外星人（数量随等级增长）"""
        self.aliens_to_spawn = (self.settings.wave_base_size +
                                (self.stats.level - 1) *
                                self.settings.wave_size_increment)
        # 让第一个外星人立刻出现
        self.last_spawn = pygame.time.get_ticks() - self.settings.spawn_interval
        self.wave_pending = False

    def _update_wave(self):
        """按节奏陆续生成外星人；本波清空后等待进入下一波"""
        if self.aliens_to_spawn > 0:
            now = pygame.time.get_ticks()
            if now - self.last_spawn >= self.settings.spawn_interval:
                self._create_alien()
                self.aliens_to_spawn -= 1
                self.last_spawn = now
        elif not self.aliens:
            # 本波全部被消灭，短暂停顿后进入下一波
            if not self.wave_pending:
                self.wave_pending = True
                self.wave_ready_time = pygame.time.get_ticks() + \
                    self.settings.wave_pause
            elif pygame.time.get_ticks() >= self.wave_ready_time:
                self.stats.level += 1
                self.sb.prep_level()
                self.settings.increase_speed()
                self._start_wave()

    def _check_keydown_events(self, event):
        """响应按键"""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = True
        elif event.key == pygame.K_q:
            self._quit_game()
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()
        elif event.key == pygame.K_p and not self.game_active:
            self.settings.initialize_dynamic_settings()
            self._start_game()
        elif event.key in (pygame.K_F11, pygame.K_f):
            self._toggle_fullscreen()

    def _check_keyup_events(self, event):
        """响应松开"""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False

    def _quit_game(self):
        """保存最高分并退出游戏"""
        self.stats.save_high_score()
        pygame.quit()
        sys.exit()

    def _fire_bullet(self):
        """创建一颗子弹，并将其加入编组 bullets 中"""
        if not self.game_active:
            return
        if len(self.bullets) < self.settings.bullets_allowed:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)

    def _update_bullets(self):
        """更新子弹的位置并删除消失的子弹"""
        self.bullets.update()

        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)

        self._check_bullet_alien_collisions()

    def _check_bullet_alien_collisions(self):
        """响应子弹和外星人碰撞"""
        collisions = pygame.sprite.groupcollide(
            self.bullets, self.aliens, True, True)

        if collisions:
            for aliens in collisions.values():
                self.stats.score += self.settings.alien_points * len(aliens)
            self.sb.prep_score()
            self.sb.check_high_score()

    def _update_aliens(self):
        """更新外星人的位置，并处理碰撞和越界"""
        self.aliens.update()

        # 检测外星人和飞船之间的碰撞
        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()

        # 检查是否有外星人到达了屏幕底端
        screen_height = self.screen.get_rect().height
        for alien in self.aliens.copy():
            if alien.rect.top >= screen_height:
                self.aliens.remove(alien)
                self._ship_hit()
                break

    def _ship_hit(self):
        """响应飞船被外星人撞到"""
        self.stats.ships_left -= 1
        self.sb.prep_ships()

        if self.stats.ships_left > 0:
            self.bullets.empty()
            self.aliens.empty()
            self.ship.center_ship()
            self._start_wave()

            # 暂停
            sleep(0.5)
        else:
            self.stats.save_high_score()
            self.game_active = False
            pygame.mouse.set_visible(True)

    def _create_alien(self):
        """在屏幕顶部随机位置生成一个外星人"""
        new_alien = Alien(self)
        self.aliens.add(new_alien)

    def _update_screen(self):
        """更新屏幕上的图像，并切换到新屏幕"""
        self.screen.fill(self.settings.bg_color)
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
        self.ship.blitme()
        self.aliens.draw(self.screen)

        # 显示得分信息
        self.sb.show_score()

        # 如果游戏处于非活动状态，就绘制 Play 按钮
        if not self.game_active:
            self.play_button.draw_button()

        # 让最近绘制的屏幕可见
        pygame.display.flip()


if __name__ == '__main__':
    ai = AlienInvasion()
    ai.run_game()
