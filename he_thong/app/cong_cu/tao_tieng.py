"""Tạo bộ tiếng bấm của app Né Kẹt (QĐ-071): sóng sin + đường bao tắt dần, tự tổng hợp, không lấy âm thanh của ai.
Chạy: python cong_cu/tao_tieng.py  ->  app/src/main/res/raw/tieng_*.wav (44,1 kHz, 16 bit, mono)."""
import os, wave
import numpy as np

SR = 44100
RA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app', 'src', 'main', 'res', 'raw')


def not_nhac(f, dai, tau, bien=1.0, boi=((1, 1.0),), tut=0.0, tre=0.0, tong=None):
    """Một nốt: tần số f (Hz), dài `dai` s, tắt dần theo hằng số `tau` s; `boi` = các họa âm (bội, biên độ);
    `tut` = tụt cao độ (tỉ lệ) trong thời gian nốt; `tre` = bắt đầu sau bao lâu."""
    n = int(SR * (tong or (tre + dai)))
    y = np.zeros(n)
    t = np.arange(int(SR * dai)) / SR
    ff = f * (1 - tut * t / dai)
    pha = 2 * np.pi * np.cumsum(ff) / SR
    s = sum(a * np.sin(k * pha) for k, a in boi)
    bao = np.exp(-t / tau) * np.minimum(1, t / 0.0015)          # vào 1,5 ms cho khỏi tiếng "bụp"
    i = int(SR * tre)
    y[i:i + len(t)] += bien * s * bao
    return y


def ghi(ten, y, to):
    y = y / max(1e-9, np.abs(y).max()) * to
    m = int(SR * 0.004)
    y[-m:] *= np.linspace(1, 0, m)                                 # tắt 4 ms cuối
    with wave.open(os.path.join(RA, f'tieng_{ten}.wav'), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((y * 32767).astype('<i2').tobytes())
    print(f'tieng_{ten}.wav  {len(y) / SR * 1000:.0f} ms')


ghi('cham', not_nhac(1250, 0.05, 0.010, boi=((1, 1), (2, 0.25)), tut=0.12), 0.40)
ghi('bat', not_nhac(880, 0.05, 0.018, tong=0.12) + not_nhac(1320, 0.07, 0.025, tre=0.045, tong=0.12), 0.36)
ghi('tat', not_nhac(1100, 0.05, 0.018, tong=0.12) + not_nhac(740, 0.07, 0.025, tre=0.045, tong=0.12), 0.32)
ghi('tich', not_nhac(2600, 0.02, 0.0035, boi=((1, 1), (1.5, 0.3))), 0.26)
ghi('xong', sum(not_nhac(f, 0.45, 0.16, boi=((1, 1), (2, 0.18), (3, 0.06)), tre=i * 0.07, tong=0.6)
                for i, f in enumerate((1046.5, 1318.5, 1568.0))), 0.34)
ghi('loi', not_nhac(392, 0.11, 0.05, boi=((1, 1), (2, 0.35)), tong=0.24) +
    not_nhac(311, 0.13, 0.06, boi=((1, 1), (2, 0.35)), tre=0.1, tong=0.24), 0.34)
