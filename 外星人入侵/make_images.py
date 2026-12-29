"""用 pygame 绘制游戏所需的飞船和外星人图片。

书中项目使用现成的 bitmap 素材，这里改为程序生成，方便直接运行。
"""
from pathlib import Path

import pygame

IMAGE_DIR = Path(__file__).parent / 'images'


def make_ship(size=(60, 48)):
    """画一艘飞船：机身 + 机翼 + 舷窗 + 尾焰"""
    width, height = size
    image = pygame.Surface(size, pygame.SRCALPHA)
    body = (0, 160, 210)
    wing = (0, 110, 160)
    pygame.draw.polygon(image, wing, [(width * 0.5, height * 0.12),
                                      (width, height * 0.78),
                                      (width * 0.62, height)])
    pygame.draw.polygon(image, wing, [(width * 0.5, height * 0.12),
                                      (0, height * 0.78),
                                      (width * 0.38, height)])
    pygame.draw.polygon(image, body, [(width * 0.5, 0),
                                      (width * 0.72, height * 0.72),
                                      (width * 0.5, height),
                                      (width * 0.28, height * 0.72)])
    pygame.draw.circle(image, (255, 230, 90),
                       (width * 0.5, height * 0.5), width * 0.1)
    pygame.draw.polygon(image, (250, 120, 30),
                        [(width * 0.44, height * 0.9),
                         (width * 0.56, height * 0.9),
                         (width * 0.5, height)])
    return image


def make_alien(size=(50, 40)):
    """画一个外星人：椭圆身体 + 眼睛 + 触角"""
    width, height = size
    image = pygame.Surface(size, pygame.SRCALPHA)
    body = (60, 180, 90)
    pygame.draw.ellipse(image, body, (0, height * 0.25, width, height * 0.7))
    pygame.draw.circle(image, body, (width * 0.5, height * 0.35),
                       width * 0.42)
    pygame.draw.circle(image, (255, 255, 255),
                       (width * 0.34, height * 0.42), width * 0.12)
    pygame.draw.circle(image, (255, 255, 255),
                       (width * 0.66, height * 0.42), width * 0.12)
    pygame.draw.circle(image, (20, 20, 20),
                       (width * 0.34, height * 0.42), width * 0.06)
    pygame.draw.circle(image, (20, 20, 20),
                       (width * 0.66, height * 0.42), width * 0.06)
    for x in (width * 0.3, width * 0.45, width * 0.6, width * 0.72):
        pygame.draw.line(image, body, (x, height * 0.72),
                         (x, height * 0.98), 2)
    return image


def make_alien_tough(size=(52, 46)):
    """画一个厚血外星人：橙红色身体 + 头顶双角，血量更厚。

    与绿色普通外星人保持一致的卡通风格，但配色和角让它一眼可区分。
    """
    width, height = size
    image = pygame.Surface(size, pygame.SRCALPHA)
    body = (220, 110, 60)     # 橙红
    dark = (160, 70, 30)      # 深橙（角 / 阴影）
    # 头顶两根小角
    pygame.draw.polygon(image, dark,
                        [(width * 0.3, height * 0.16),
                         (width * 0.22, height * 0.0),
                         (width * 0.42, height * 0.12)])
    pygame.draw.polygon(image, dark,
                        [(width * 0.7, height * 0.16),
                         (width * 0.78, height * 0.0),
                         (width * 0.58, height * 0.12)])
    # 比普通外星人更壮实的椭圆身体
    pygame.draw.ellipse(image, body, (0, height * 0.2, width, height * 0.72))
    pygame.draw.circle(image, body, (width * 0.5, height * 0.3),
                       width * 0.46)
    # 眉心一道横记，表示精英
    pygame.draw.rect(image, dark,
                     (width * 0.3, height * 0.28, width * 0.4, height * 0.06),
                     border_radius=2)
    pygame.draw.circle(image, (255, 255, 255),
                       (width * 0.34, height * 0.42), width * 0.12)
    pygame.draw.circle(image, (255, 255, 255),
                       (width * 0.66, height * 0.42), width * 0.12)
    pygame.draw.circle(image, (20, 20, 20),
                       (width * 0.34, height * 0.42), width * 0.06)
    pygame.draw.circle(image, (20, 20, 20),
                       (width * 0.66, height * 0.42), width * 0.06)
    for x in (width * 0.3, width * 0.5, width * 0.7):
        pygame.draw.line(image, dark, (x, height * 0.68),
                         (x, height * 0.96), 3)
    return image


def main():
    IMAGE_DIR.mkdir(exist_ok=True)
    pygame.image.save(make_ship(), IMAGE_DIR / 'ship.bmp')
    pygame.image.save(make_alien(), IMAGE_DIR / 'alien.bmp')
    pygame.image.save(make_alien_tough(), IMAGE_DIR / 'alien_tough.bmp')
    print(f'已生成图片: {IMAGE_DIR}')


if __name__ == '__main__':
    main()
