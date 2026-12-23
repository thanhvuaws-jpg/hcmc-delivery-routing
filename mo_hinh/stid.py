"""
QĐ-073 hướng 5: mạng kiểu STID (Shao và cộng sự, CIKM 2022: MLP + nhúng định danh đoạn / giờ / thứ) cho 7.533 đoạn, có thêm
vector TRẠNG THÁI TOÀN MẠNG (chiếu tuyến tính độ lệch của mọi đoạn xuống ít chiều, thay cho tích chập đồ thị dày).
Dự báo cùng lúc 3 tầm: r(t+h) = hồ sơ TRUNG VỊ ở giờ đích + phần mạng học được. Mất mát L1 như thước đo.

Toàn bộ dữ liệu nằm sẵn trên GPU (float16), mỗi bước học lấy trọn vài khung × mọi đoạn nên không có bước nạp dữ liệu.
Chạy:  python stid.py --fold=B --vong=10 --buoc=200 [--an=256] [--hat=1] [--luu]
Ra:    dòng trong ket_qua/cai_tien/thu.jsonl; --luu ghi dự báo mọi ô chấm để ghép với GBM (stid_<fold>_<hat>.npz).
"""
import json
import os
import sys
import time

import numpy as np
import torch
from torch import nn

from dac_trung_kho import ma_tran_ke
from kho import GOC, LICH, O, TINH, Kho, moc_ls
from thu_ho_so import FOLD, ho_so_nhan_qua, loai_ngay, phan_vi_nhan_qua

TB = torch.device('cuda')
RA = os.path.join(GOC, 'mo_hinh', 'ket_qua', 'cai_tien')
TAM = (15, 30, 60)
TRE = list(range(0, 13))                                 # độ lệch 13 khung gần nhất (3 giờ)


class DuLieu:
    """Mọi ma trận (T + 4) × N trên GPU, float16; NaN -> 0 kèm mặt nạ."""

    def __init__(self, kho, cat):
        T, N = kho.T, kho.N
        self.T, self.N, self.cat = T, N, cat
        D = T // O
        R3 = np.concatenate([kho.R[:D * O].reshape(D, O, N), np.full((1, O, N), np.nan, np.float32)])
        loai = np.append(loai_ngay(kho), (kho.khung[-1].dayofweek + 1) % 7)
        P = {'p1': ho_so_nhan_qua(R3, loai, 20, .35, .04, [1, .5])}
        P['p2'] = ho_so_nhan_qua(R3, loai, 1e6, 1, 0, [1])
        P['p3'] = ho_so_nhan_qua(R3, loai, 1e6, 0, 0, [1])
        P['dd'] = np.sqrt(np.maximum(ho_so_nhan_qua((R3 - P['p1']) ** 2, loai, 1e6, .5, .1, [1, .5]), 0))
        P = {c: m.reshape(-1, N) for c, m in P.items()}
        P |= {f'q{round(100 * q)}': m for q, m in phan_vi_nhan_qua(kho).items()}      # gốc của dự báo: trung vị q50
        len_gpu = lambda m: torch.tensor(np.nan_to_num(m), device=TB, dtype=torch.float16)
        E = kho.R - P['p1'][:T]
        # thiếu hồ sơ (ngày đầu): lấy P2 rồi P3; vẫn thiếu thì ô đó không dùng
        self.co_r = torch.tensor(~np.isnan(kho.R), device=TB)
        self.co_p = torch.tensor(~np.isnan(P['q50']), device=TB)
        self.R, self.E = len_gpu(kho.R), len_gpu(E)
        self.co_e = torch.tensor(~np.isnan(E), device=TB)
        self.P = {c: len_gpu(m) for c, m in P.items()}
        r5 = np.array(kho.doc('r5', 3)).reshape(T, 3, N)
        self.L5 = [len_gpu(r5[:, j] - P['p1'][:T]) for j in range(3)]          # ba lượt chụp 5 phút của khung t
        self.S = []                                                       # TB độ lệch của hàng xóm (bốn cỡ) ở khung t
        for ten, w in ma_tran_ke(kho).items():
            ra = torch.empty((T, N), device=TB, dtype=torch.float16)
            for i in range(0, T, 512):
                e, m = self.E[i:i + 512].float(), self.co_e[i:i + 512].float()
                ra[i:i + 512] = ((e @ w) / (m @ w).clamp(min=1)).half()
            self.S.append(ra)
        torch.cuda.empty_cache()
        self.phu = [len_gpu(np.asarray(kho.doc(c)) * s) for c, s in (('su_co', .5), ('tre_su_co_s', 1 / 600), ('ty_le_dong', 1),
                                                                      ('mua_db_1', .3), ('kn_mua_db_1', .01))]
        lich = np.nan_to_num(kho.lich[LICH].to_numpy(np.float32))
        self.lich = torch.tensor(lich, device=TB)
        self.o = torch.tensor(np.concatenate([kho.o, kho.o[:4]]), device=TB, dtype=torch.long)     # khung cuối là 23:45
        self.loai = torch.tensor(np.repeat(loai, O)[:T + 4], device=TB, dtype=torch.long)
        t = kho.tinh[TINH[1:]].to_numpy(np.float32)
        t = np.nan_to_num((np.log1p(np.abs(t)) - np.nanmean(np.log1p(np.abs(t)), 0)) / (np.nanstd(np.log1p(np.abs(t)), 0) + 1e-6))
        self.tinh = torch.tensor(t, device=TB)
        self.lp = torch.tensor(kho.tinh['loai'].cat.codes.to_numpy(), device=TB, dtype=torch.long)

    def goi(self, t, n=slice(None)):
        """Đầu vào số của các khung t (B,) cho mọi đoạn -> (B, N, C), kèm E đầy đủ của khung (cho trạng thái toàn mạng)."""
        c = [self.R[t]]
        for s in TRE:
            c.append(self.E[t - s])
        c += [x[t - s] for s in (0, 1) for x in self.L5]
        c += [self.co_e[t - s] for s in (0, 1, 2, 4)]
        c += [s[t] for s in self.S] + [s[t - 1] for s in self.S] + [s[t - 4] for s in self.S]
        for k in (1, 2, 4):
            c += [self.P[p][t + k] - (0 if p in ('q50', 'dd') else self.P['q50'][t + k]) for p in self.P]
            c.append(self.R[t] - self.P['q50'][t + k])
            c += [self.E[t + k - O], self.E[t + k - 2 * O], self.E[(t + k - 7 * O).clamp(min=0)]]
        c += [p[t] for p in self.phu]
        return torch.stack([v[:, n].half() for v in c], -1).float()

    def nhan(self, t, n=slice(None)):
        y = torch.stack([(self.R[(t + k).clamp(max=self.T - 1)] - self.P['q50'][t + k]).float() for k in (1, 2, 4)], -1)
        m = torch.stack([self.co_r[(t + k).clamp(max=self.T - 1)] & (t + k < self.T)[:, None] & self.co_r[t] & self.co_p[t + k]
                         for k in (1, 2, 4)], -1)
        return y[:, n], m[:, n]


class Khoi(nn.Module):
    def __init__(self, d, bo):
        super().__init__()
        self.n = nn.LayerNorm(d)
        self.a, self.b, self.bo = nn.Linear(d, 2 * d), nn.Linear(2 * d, d), nn.Dropout(bo)

    def forward(self, x):
        return x + self.bo(self.b(nn.functional.gelu(self.a(self.n(x)))))


class STID(nn.Module):
    def __init__(self, N, C, an=256, lop=3, nut=32, chung=48, bo=0.1):
        super().__init__()
        self.nut, self.nut_o = nn.Embedding(N, nut), nn.Embedding(N, 16)
        self.o, self.thu, self.lp = nn.Embedding(O, 16), nn.Embedding(7, 8), nn.Embedding(16, 8)
        self.chieu = nn.Linear(3 * N, chung)                              # trạng thái toàn mạng: E ở t, t−1, t−4
        self.bo_mang = nn.Dropout(0.2)
        self.vao = nn.Linear(C + nut + 16 + 8 + 8 + chung + len(LICH) + len(TINH) - 1, an)
        self.khoi = nn.ModuleList([Khoi(an, bo) for _ in range(lop)])
        self.ra = nn.Sequential(nn.LayerNorm(an), nn.Linear(an, 3))
        nn.init.normal_(self.nut.weight, std=0.1)
        nn.init.zeros_(self.ra[1].weight)
        nn.init.normal_(self.chieu.weight, std=0.01)

    def forward(self, x, d, t, n=slice(None)):
        B, N, _ = x.shape
        toan = torch.cat([d.E[t], d.E[t - 1], d.E[t - 4]], -1).float()
        z = torch.tanh(self.chieu(self.bo_mang(toan)))
        khung = torch.cat([z, self.o(d.o[t + 4]), self.thu(d.loai[t + 4]), d.lich[t]], -1)[:, None].expand(B, N, -1)
        nut = torch.cat([self.nut.weight[n], self.lp(d.lp[n]), d.tinh[n]], -1)[None].expand(B, N, -1)
        h = self.vao(torch.cat([x, khung, nut], -1))
        for k in self.khoi:
            h = k(h)
        return self.ra(h)


def cham(m, d, dau, cuoi):
    """MAE (điểm %) từng tầm trên bộ ô chặt; trả cả dự báo (khung, N, 3) float16 ở CPU."""
    m.eval()
    tong, dem, ra = torch.zeros(3, device=TB, dtype=torch.float64), torch.zeros(3, device=TB), []
    with torch.no_grad():
        for i in range(dau, cuoi + 1, 8):
            t = torch.arange(i, min(i + 8, cuoi + 1), device=TB)
            p = torch.stack([torch.where(d.co_p[t + k], d.P['q50'][t + k], d.R[t]).float() for k in (1, 2, 4)], -1)   # ô chưa có hồ sơ: r hiện tại
            y = torch.stack([d.R[(t + k).clamp(max=d.T - 1)].float() for k in (1, 2, 4)], -1) - p
            mk = torch.stack([d.co_r[(t + k).clamp(max=d.T - 1)] & d.co_r[t] for k in (1, 2, 4)], -1)       # đúng bộ ô chặt
            mk = mk & (t[:, None] + torch.tensor([1, 2, 4], device=TB) <= cuoi)[:, None]
            q = (p + m(d.goi(t), d, t) * torch.stack([d.co_p[t + k] for k in (1, 2, 4)], -1)).clamp(0, 1)
            tong += ((q - p - y).abs() * mk).sum((0, 1), dtype=torch.float64)
            dem += mk.sum((0, 1))
            ra.append(q.half().cpu())
    m.train()
    return (100 * tong / dem).cpu().numpy(), torch.cat(ra).numpy()


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = dict(x[2:].split('=', 1) if '=' in x else (x[2:], '1') for x in sys.argv[1:])
    os.makedirs(RA, exist_ok=True)
    hat, vong, an, lo = int(a.get('hat', 1)), int(a.get('vong', 10)), int(a.get('an', 256)), int(a.get('lo', 24))
    so_nut = int(a.get('nut', 2048))
    kho = Kho('2026-12-08 23:45')
    for fo in a.get('fold', 'B').split(','):
        torch.manual_seed(hat)
        t0 = time.time()
        hoc_toi, dau, cuoi = FOLD[fo]
        cat, dau, cuoi = kho.moc(hoc_toi) + 1, kho.moc(dau), kho.moc(cuoi)
        d = DuLieu(kho, cat)
        C = d.goi(torch.tensor([cat], device=TB)).shape[-1]
        m = STID(kho.N, C, an, int(a.get('lop', 3)), bo=float(a.get('bo', .1))).to(TB)
        nhung = [p for n, p in m.named_parameters() if 'nut' in n or 'chieu' in n]
        khac = [p for n, p in m.named_parameters() if not ('nut' in n or 'chieu' in n)]
        lr = float(a.get('lr', 2e-3))
        op = torch.optim.AdamW([{'params': nhung, 'weight_decay': float(a.get('wdn', .1))}, {'params': khac, 'weight_decay': .01}], lr)
        khung = torch.arange(3 * O, cat - 4, device=TB)                        # nhãn 60 phút không vượt mốc học
        khung = khung[d.co_r[khung].float().mean(1) > .2]
        buoc = int(a.get('buoc', 200))                       # một 'vòng' = bấy nhiêu bước, mỗi bước lo khung × so_nut đoạn
        lich = torch.optim.lr_scheduler.OneCycleLR(op, lr, total_steps=vong * buoc, pct_start=.15)
        # float32: GTX 1650 nhân ma trận float16 chậm gấp ~5 lần float32 (đo 23/12), nên KHÔNG dùng autocast.
        tbm = torch.optim.swa_utils.AveragedModel(m, multi_avg_fn=torch.optim.swa_utils.get_ema_multi_avg_fn(.998))
        print(f'fold {fo}: {len(khung)} khung hoc, {C} kenh, {sum(p.numel() for p in m.parameters()) / 1e6:.2f} trieu tham so, '
              f'GPU {torch.cuda.memory_allocated() / 2**30:.2f} GiB, chuan bi {time.time() - t0:.0f}s', flush=True)
        for v in range(vong):
            t1, tb = time.time(), 0.0
            for _ in range(buoc):
                t = khung[torch.randint(len(khung), (lo,), device=TB)]
                n = torch.randperm(kho.N, device=TB)[:so_nut]
                y, mk = d.nhan(t, n)
                l = ((m(d.goi(t, n), d, t, n) - y).abs() * mk).sum() / mk.sum()
                op.zero_grad(set_to_none=True)
                l.backward()
                nn.utils.clip_grad_norm_(m.parameters(), 1.0)
                op.step()
                lich.step()
                tbm.update_parameters(m)
                tb += l.detach()
            if v == vong - 1 or (v + 1) % 2 == 0:
                s0 = cham(m, d, dau, cuoi)[0]
                s, du = cham(tbm, d, dau, cuoi)                # chấm bằng trọng số trung bình mũ
                print(f'vong {v + 1:3d} hoc {100 * float(tb) / buoc:.3f} | cham {s0.round(4)} EMA {s.round(4)} | {time.time() - t1:.0f}s '
                      f'GPU {torch.cuda.max_memory_allocated() / 2**30:.2f}', flush=True)
        for h, x in zip(TAM, s):
            open(os.path.join(RA, 'thu.jsonl'), 'a', encoding='utf-8').write(json.dumps(
                {'luc': time.strftime('%Y-%m-%d %H:%M'), 'mo_hinh': 'stid', 'fold': fo, 'tam': h, 'mae': round(float(x), 4), 'tham_so': a}) + '\n')
        if 'luu' in a:
            np.savez(os.path.join(RA, f'stid_{a.get("ten", "")}{fo}_{hat}.npz'), du=du, dau=dau, cuoi=cuoi)
            torch.save(tbm.module.state_dict(), os.path.join(RA, f'stid_{a.get("ten", "")}{fo}_{hat}.pt'))
        print(f'fold {fo} xong {time.time() - t0:.0f}s', flush=True)
        del d, m, op


if __name__ == '__main__':
    main()
