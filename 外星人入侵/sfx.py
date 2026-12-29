"""用 numpy 合成游戏音效（击杀外星人、拾取奖励），避免外部素材依赖。"""
import array

import numpy as np
import pygame

SAMPLE_RATE = 22050

def _to_sound(samples):
    """把归一化浮点采样转换为 pygame Sound"""
    pcm = (samples * 32767).astype(np.int16)
    sound = pygame.mixer.Sound(buffer=array.array('h', pcm))
    return sound


def _make_kill_sound():
    """短促的爆裂声：白噪声快速衰减"""
    n = int(SAMPLE_RATE * 0.08)
    t = np.arange(n)
    noise = np.random.uniform(-1, 1, n)
    env = np.exp(-t / (SAMPLE_RATE * 0.018))
    return (noise * env).astype(np.float32)


def _make_reward_sound():
    """上升的电子音：两段滑音叠加"""
    n = int(SAMPLE_RATE * 0.22)
    t = np.arange(n)[:, None]
    base = 660 * np.exp(3.0 * t[:, 0] / n)
    vib = 1.35 + 0.35 * np.sin(2 * np.pi * 7.0 * t[:, 0] / n)
    tone = 0.5 * np.sin(2 * np.pi * base * t[:, 0] / SAMPLE_RATE)
    tone += 0.3 * np.sin(2 * np.pi * (base * 1.5 * vib) * t[:, 0] / SAMPLE_RATE)
    env = np.clip(1.0 - t[:, 0] / n, 0.0, 1.0) ** 1.5
    total = tone * env
    total *= 0.6 / (np.max(np.abs(total)) + 1e-9)
    return total.astype(np.float32)


def _make_wave_sound():
    """波次开始的提示音：上行三音琶音（E-G-B），卡通式起跳音"""
    freqs = (659.25, 783.99, 987.77)   # E5, G5, B5
    note_len = int(SAMPLE_RATE * 0.10)
    gap = int(SAMPLE_RATE * 0.015)
    pieces = []
    for f in freqs:
        t = np.arange(note_len)
        env = np.sin(np.pi * t / note_len) ** 1.5   # 短促、无爆音
        tone = 0.55 * np.sin(2 * np.pi * f * t / SAMPLE_RATE)
        tone += 0.2 * np.sin(2 * np.pi * f * 2 * t / SAMPLE_RATE)
        pieces.append(tone * env)
        pieces.append(np.zeros(gap))
    total = np.concatenate(pieces)
    total *= 0.7 / (np.max(np.abs(total)) + 1e-9)
    return total.astype(np.float32)


class SoundBank:
    """预生成并缓存击杀 / 拾取音效"""

    def __init__(self):
        self.kill = None
        self.reward = None
        self.wave = None
        try:
            pygame.mixer.pre_init(SAMPLE_RATE, -16, 1, 256)
            pygame.mixer.init()
            self.kill = _to_sound(_make_kill_sound())
            self.reward = _to_sound(_make_reward_sound())
            self.wave = _to_sound(_make_wave_sound())
        except (pygame.error, Exception):
            # 没有可用音频设备时静默禁用音效
            self.kill = None
            self.reward = None
            self.wave = None

    def play_kill(self):
        if self.kill is not None:
            self.kill.play()

    def play_reward(self):
        if self.reward is not None:
            self.reward.play()

    def play_wave(self):
        if self.wave is not None:
            self.wave.play()
