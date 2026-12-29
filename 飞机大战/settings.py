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

        # 子弹设置
        self.bullet_width = 3
        self.bullet_height = 15
        self.bullet_color = (60, 60, 60)
        self.bullets_allowed = 3

        # 外星人设置：每一波的外星人陆续从屏幕顶部出现
        self.wave_base_size = 10        # 第 1 波的外星人数量
        self.wave_size_increment = 5    # 每升一级多出的外星人数量
        self.wave_pause = 1500          # 两波之间的间隔（毫秒）
        self.min_spawn_interval = 250   # 出现间隔的下限（毫秒）

        # 以什么速度加快游戏的节奏
        self.speedup_scale = 1.1
        # 外星人分数的提高速度
        self.score_scale = 1.5

        self.initialize_dynamic_settings()

    def initialize_dynamic_settings(self):
        """初始化随游戏进行而变化的设置"""
        self.ship_speed = 7.0
        self.bullet_speed = 10.0
        self.alien_speed = 1.5          # 外星人向下移动的速度
        self.alien_drift = 1.0          # 外星人左右漂移的最大速度
        self.spawn_interval = 900       # 相邻两个外星人出现的间隔（毫秒）

        # 记分设置
        self.alien_points = 50

    def increase_speed(self):
        """提高速度设置和外星人分数"""
        self.ship_speed *= self.speedup_scale
        self.bullet_speed *= self.speedup_scale
        self.alien_speed *= self.speedup_scale
        self.alien_drift *= self.speedup_scale
        self.spawn_interval = max(self.min_spawn_interval,
                                  int(self.spawn_interval / self.speedup_scale))

        self.alien_points = int(self.alien_points * self.score_scale)
