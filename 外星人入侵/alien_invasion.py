import random
import sys

import pygame

from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard
from button import Button
from ship import Ship
from bullet import Bullet
from alien import Alien
from reward import Reward
from sfx import SoundBank


class AlienInvasion:
    """管理游戏资源和行为的类"""

    def __init__(self):
        """初始化游戏并创建游戏资源"""
        pygame.init()
        self.clock = pygame.time.Clock()
        self.settings = Settings()
        # 载入音效（击杀外星人、拾取奖励）；无音频设备时自动禁用
        self.sfx = SoundBank()

        self._make_screen()
        pygame.display.set_caption("Alien Invasion")
        # 鼠标光标始终可见（方便点击 Pause 等按钮）
        pygame.mouse.set_visible(True)

        # 创建一个用于存储游戏统计信息的实例，并创建记分牌
        self.stats = GameStats(self)
        self.sb = Scoreboard(self)

        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()
        self.rewards = pygame.sprite.Group()

        # 每一波陆续生成外星人的状态
        self.aliens_to_spawn = 0
        self.last_spawn = 0
        self.wave_pending = False
        self.wave_ready_time = 0

        # 失去飞船后的短暂停顿（用时间戳实现，不阻塞事件循环）
        self.pause_until = 0

        # 本帧是否已经通过按键事件发射过子弹（避免按住空格时同帧重复发射）
        self._fired_this_frame = False

        # 游戏启动后处于非活动状态
        self.game_active = False
        # 游戏中是否被玩家暂停（按 Esc 切换）
        self.game_paused = False

        # 创建 Play 按钮
        self.play_button = Button(self, "Play")
        self.paused_font = pygame.font.SysFont(None, 72)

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
        if not self.game_active:
            # 游戏中调整窗口不应把飞船传送到中央
            self.ship.center_ship()
        self.sb.prep_images()

    def _on_resize(self):
        """窗口尺寸变化后更新尺寸并重新布局各元素"""
        self.settings.screen_width, self.settings.screen_height = \
            self.screen.get_size()
        if not self.settings.fullscreen:
            # 记住用户调整后的窗口尺寸，切回窗口模式时沿用
            self.settings.window_width = self.settings.screen_width
            self.settings.window_height = self.settings.screen_height
        self.play_button.center()
        if not self.game_active:
            self.ship.center_ship()
        self.sb.prep_images()

    def run_game(self):
        """开始游戏的主循环"""
        while True:
            self._fired_this_frame = False
            self._check_events()

            if (self.game_active and not self.game_paused and
                    pygame.time.get_ticks() >= self.pause_until):
                # 按住空格持续射击（受同时子弹数上限限制）
                if (not self._fired_this_frame and
                        pygame.key.get_pressed()[pygame.K_SPACE]):
                    self._fire_bullet()
                self.ship.update()
                self._update_bullets()
                self._update_aliens()
                if self.game_active:
                    self._update_rewards()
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
            elif (event.type == pygame.MOUSEBUTTONDOWN and
                  event.button == 1):
                self._check_play_button(event.pos)
            elif event.type in (pygame.WINDOWRESIZED, pygame.VIDEORESIZE):
                self._on_resize()

    def _toggle_pause(self):
        """在暂停和继续之间切换（按 Esc）"""
        self.game_paused = not self.game_paused

    def _check_play_button(self, mouse_pos):
        """在玩家单击 Play 按钮时开始新游戏"""
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)
        if button_clicked and not self.game_active:
            self.settings.initialize_dynamic_settings()
            self._start_game()

    def _start_game(self):
        """重置统计信息并开始游戏"""
        self.stats.reset_stats()
        self.sb.toast_image = None
        self.sb.prep_images()
        self.game_active = True

        self.bullets.empty()
        self.aliens.empty()
        self.rewards.empty()
        self.ship.center_ship()
        self.ship.moving_left = False
        self.ship.moving_right = False
        self.ship.moving_up = False
        self.ship.moving_down = False
        self.pause_until = 0
        self.game_paused = False

        self._start_wave()

    def _start_wave(self):
        """开始生成新一波外星人（数量随等级增长）"""
        self.aliens_to_spawn = (self.settings.wave_base_size +
                                (self.stats.level - 1) *
                                self.settings.wave_size_increment)
        # 让第一个外星人立刻出现
        self.last_spawn = pygame.time.get_ticks() - self.settings.spawn_interval
        self.wave_pending = False

        # 波次开始的提示与音效
        self.sfx.play_wave()
        self.sb.show_toast(f"Wave {self.stats.level}", duration=1200)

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
        elif event.key == pygame.K_UP:
            self.ship.moving_up = True
        elif event.key == pygame.K_DOWN:
            self.ship.moving_down = True
        elif event.key == pygame.K_q:
            self._quit_game()
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()
        elif event.key == pygame.K_ESCAPE and self.game_active:
            self._toggle_pause()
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
        elif event.key == pygame.K_UP:
            self.ship.moving_up = False
        elif event.key == pygame.K_DOWN:
            self.ship.moving_down = False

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
            self._fired_this_frame = True

    def _update_bullets(self):
        """更新子弹的位置并删除消失的子弹"""
        self.bullets.update()

        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)

        self._check_bullet_alien_collisions()

    def _check_bullet_alien_collisions(self):
        """响应子弹和外星人碰撞：厚血外星人需要多次命中才会被击毁"""
        scored = False
        for bullet in self.bullets.copy():
            hit = pygame.sprite.spritecollide(bullet, self.aliens, False)
            if not hit:
                continue
            # 子弹命中一个外星人后立即消失
            self.bullets.remove(bullet)
            alien = hit[0]
            alien.hp -= 1
            if alien.hp > 0:
                # 厚血外星人没有被击毁，留在场上
                continue
            # 外星人被击毁：移除、计分、可能掉落奖励
            self.sfx.play_kill()
            self.aliens.remove(alien)
            self.stats.score += (self.settings.tough_alien_points
                                 if alien.tough
                                 else self.settings.alien_points)
            self._maybe_drop_reward(alien)
            scored = True
        if scored:
            self.sb.prep_score()
            self.sb.check_high_score()

    def _maybe_drop_reward(self, alien):
        """按概率在被击毁的外星人位置掉落一个升级奖励"""
        if random.random() < self.settings.reward_drop_chance:
            self.rewards.add(Reward(self, alien.rect.center))

    def _update_rewards(self):
        """更新掉落的奖励：移动、越界删除，并检测飞船是否接到"""
        self.rewards.update()

        screen_height = self.screen.get_rect().height
        for reward in self.rewards.copy():
            if reward.rect.top >= screen_height:
                self.rewards.remove(reward)

        # 飞船接到奖励后生效
        for reward in pygame.sprite.spritecollide(self.ship,
                                                  self.rewards, True):
            self._apply_reward(reward)

    def _apply_reward(self, reward):
        """把奖励效果累加到飞船的升级项上，并在界面上给出提示"""
        if reward.kind == 'speed':
            self.settings.ship_speed *= 1 + reward.amount
            self.settings.ship_speed = min(
                self.settings.ship_speed, self.settings.max_ship_speed)
            msg = f"SPEED +{round(reward.amount * 100)}%"
        elif reward.kind == 'thick':
            self.settings.bullet_width_bonus += reward.amount
            self.settings.bullet_width_bonus = min(
                self.settings.bullet_width_bonus,
                self.settings.max_bullet_width_bonus)
            msg = f"BULLET WIDTH +{round(reward.amount * 100)}%"
        elif reward.kind == 'bullet':
            self.settings.bullets_allowed += reward.amount
            self.settings.bullets_allowed = min(
                self.settings.bullets_allowed,
                self.settings.max_bullets_allowed)
            msg = f"AMMO +{reward.amount}"
        self.sfx.play_reward()
        self.sb.prep_upgrades()
        self.sb.show_toast(msg)

    def _update_aliens(self):
        """更新外星人的位置，并处理碰撞和越界"""
        self.aliens.update()

        # 检测外星人和飞船之间的碰撞
        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()
            if not self.game_active:
                return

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
            self.rewards.empty()
            self.ship.center_ship()
            self._start_wave()

            # 暂停（不阻塞事件循环，由主循环跳过更新）
            self.pause_until = (pygame.time.get_ticks() +
                                self.settings.ship_hit_pause)
        else:
            self.bullets.empty()
            self.aliens.empty()
            self.rewards.empty()
            self.ship.center_ship()
            self.stats.save_high_score()
            self.game_active = False
            pygame.mouse.set_visible(True)

    def _create_alien(self):
        """在屏幕顶部随机位置生成一个外星人

        第 tough_alien_level 波起，按 tough_alien_ratio 随机混合出现
        普通（绿色，1 点血）与厚血（橙色，2 点血）外星人。
        """
        tough = (self.stats.level >= self.settings.tough_alien_level and
                 random.random() < self.settings.tough_alien_ratio)
        new_alien = Alien(self, tough=tough)
        self.aliens.add(new_alien)

    def _update_screen(self):
        """更新屏幕上的图像，并切换到新屏幕"""
        self.screen.fill(self.settings.bg_color)
        # 最高分、得分、等级、升级状态栏放在最底层，
        # 飞船、子弹、外星人都绘制在它们上面
        self.sb.show_back_layer()
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
        self.ship.blitme()
        self.aliens.draw(self.screen)
        self.rewards.draw(self.screen)

        # 显示得分信息
        self.sb.show_score()

        # 如果游戏处于非活动状态，就绘制 Play 按钮
        if not self.game_active:
            self.play_button.draw_button()
        elif self.game_paused:
            paused_image = self.paused_font.render(
                "PAUSED", True, (200, 60, 0))
            paused_rect = paused_image.get_rect(
                center=self.screen.get_rect().center)
            self.screen.blit(paused_image, paused_rect)

        # 让最近绘制的屏幕可见
        pygame.display.flip()


if __name__ == '__main__':
    ai = AlienInvasion()
    ai.run_game()
