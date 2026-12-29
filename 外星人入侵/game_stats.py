from pathlib import Path

HIGH_SCORE_FILE = Path(__file__).parent / 'high_score.txt'


class GameStats:
    """跟踪游戏的统计信息"""

    def __init__(self, ai_game):
        """初始化统计信息"""
        self.settings = ai_game.settings
        self.reset_stats()

        # 在任何情况下都不应重置最高分（从文件中读取历史最高分）
        self.high_score = self._load_high_score()

    def reset_stats(self):
        """初始化在游戏运行期间可能变化的统计信息"""
        self.ships_left = self.settings.ship_limit
        self.score = 0
        self.level = 1

    def _load_high_score(self):
        """读取保存的最高分"""
        try:
            return int(HIGH_SCORE_FILE.read_text())
        except (OSError, ValueError):
            # 文件不存在、无权限、编码错误或内容不是数字时都按 0 处理
            return 0

    def save_high_score(self):
        """保存最高分"""
        try:
            HIGH_SCORE_FILE.write_text(str(self.high_score))
        except OSError as err:
            print(f"无法保存最高分: {err}")
