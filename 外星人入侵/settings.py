class Settings:
    """存储游戏《外星人入侵》中所有设置的类"""

    def __init__(self):
        """初始化游戏的静态设置"""
        # 屏幕设置：默认窗口模式（带标题栏，可关闭 / 最小化 / 缩放）
        # 全屏可通过 F11 / F 或窗口右上角的绿色按钮切换
        self.fullscreen = False
        self.window_width = 1200
        self.window_height = 800
        # 实际屏幕尺寸，创建窗口后由主程序根据真实分辨率更新
        self.screen_width = self.window_width
        self.screen_height = self.window_height
        self.bg_color = (230, 230, 230)

        # 飞船设置
        self.ship_limit = 3
        self.ship_hit_pause = 500       # 飞船被撞后的暂停时间（毫秒）
        self.base_ship_speed = 8.4      # 基础飞船速度（原 7.0 提升 20%）
        self.max_ship_speed = self.base_ship_speed * 4  # 飞船速度上限（400%）
        self.ship_zone_ratio = 0.2      # 飞船可活动的底部区域占屏幕高度的比例

        # 子弹设置
        self.bullet_width = 4           # 原 3px 加粗 10%（3.3px）后取整为 4px
        self.bullet_height = 15
        self.bullet_color = (60, 60, 60)
        self.bullets_allowed = 3        # 基础同时子弹数，之后由奖励累加

        # 升级奖励设置（击毁外星人后掉落，飞船接到才生效）
        self.reward_drop_chance = 0.3   # 每个被击毁的外星人掉落奖励的概率
        self.reward_speed = 2.0         # 奖励下落的像素速度
        self.speed_reward_bonus = 0.10  # 每次速度奖励：飞船速度 +10%
        self.thick_reward_bonuses = (0.10, 0.15, 0.20)   # 子弹加粗：+10% / 15% / 20%
        self.bullet_reward_bonuses = (1, 3, 5, 10)       # 子弹数量：+1 / +3 / +5 / +10
        self.max_bullets_allowed = 100   # 子弹数量上限（AMMO 最高叠加到 100）
        self.max_bullet_width_bonus = 2.0  # 子弹加粗上限（最高 200%）

        # 外星人设置：每一波的外星人陆续从屏幕顶部出现
        self.wave_base_size = 10        # 第 1 波的外星人数量
        self.wave_size_increment = 5    # 每升一级多出的外星人数量
        self.wave_pause = 1500          # 两波之间的间隔（毫秒）
        self.min_spawn_interval = 250   # 出现间隔的下限（毫秒）

        # 厚血外星人设置（后期出现，与普通外星人随机混合）
        self.tough_alien_level = 3      # 从第几波起开始出现厚血外星人
        self.tough_alien_ratio = 0.25   # 后期随机生成时厚血外星人占的比例
        self.tough_alien_points = 100   # 厚血外星人分值（普通 50 的两倍）

        # 以什么速度加快游戏的节奏
        self.speedup_scale = 1.1
        # 外星人分数的提高速度
        self.score_scale = 1.5

        self.initialize_dynamic_settings()

    def initialize_dynamic_settings(self):
        """初始化随游戏进行而变化的设置"""
        self.ship_speed = self.base_ship_speed
        self.bullet_speed = 10.0
        self.alien_speed = 1.5          # 外星人向下移动的速度
        self.alien_drift = 1.0          # 外星人左右漂移的最大速度
        self.spawn_interval = 900       # 相邻两个外星人出现的间隔（毫秒）

        # 由奖励累加的飞船升级项（新游戏时清零）
        self.bullet_width_bonus = 0.0   # 子弹额外加粗比例
        self.bullets_allowed = 3        # 同时存在的子弹上限

        # 记分设置
        self.alien_points = 50

    def increase_speed(self):
        """提高外星人的难度设置和分数（飞船升级只来自奖励）"""
        self.alien_speed *= self.speedup_scale
        self.alien_drift *= self.speedup_scale
        self.spawn_interval = max(self.min_spawn_interval,
                                  int(self.spawn_interval / self.speedup_scale))

        self.alien_points = int(self.alien_points * self.score_scale)
