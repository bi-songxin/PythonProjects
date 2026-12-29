import pygame.font


class Button:
    """为游戏创建按钮的类"""

    def __init__(self, ai_game, msg, width=200, height=50, font_size=48):
        """初始化按钮的属性"""
        self.ai_game = ai_game
        self.msg = msg

        # 设置按钮的尺寸和其他属性
        self.width, self.height = width, height
        self.button_color = (0, 135, 0)
        self.text_color = (255, 255, 255)
        self.font = pygame.font.SysFont(None, font_size)

        # 创建按钮的 rect 对象，并使其居中
        self.rect = pygame.Rect(0, 0, self.width, self.height)
        self.center()

    def center(self):
        """让按钮在（可能已变化的）屏幕中央居中"""
        self.screen = self.ai_game.screen
        self.screen_rect = self.screen.get_rect()
        self.rect.center = self.screen_rect.center
        self._prep_msg(self.msg)

    def place(self, **anchors):
        """把按钮放到指定的锚点位置，如 place(bottomright=(x, y))"""
        self.screen = self.ai_game.screen
        self.screen_rect = self.screen.get_rect()
        for attr, value in anchors.items():
            setattr(self.rect, attr, value)
        self._prep_msg(self.msg)

    def set_msg(self, msg):
        """更换按钮文字（如 Pause / Resume）"""
        self.msg = msg
        self._prep_msg(msg)

    def _prep_msg(self, msg):
        """将 msg 渲染为图像，并使其在按钮上居中"""
        self.msg_image = self.font.render(msg, True, self.text_color,
                                          self.button_color)
        self.msg_image_rect = self.msg_image.get_rect()
        self.msg_image_rect.center = self.rect.center

    def draw_button(self):
        """绘制一个用颜色填充的按钮，再绘制文本"""
        self.screen.fill(self.button_color, self.rect)
        self.screen.blit(self.msg_image, self.msg_image_rect)
