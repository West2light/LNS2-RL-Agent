# Nhat Ky Thuc Nghiem: Benchmark Lan 1

*Ngay: 2026-03-08*
*Cau hinh: Maps 60 agents, 10x10 (maps_60_10_10_0.175)*

---

## 1. Ket Qua Thu Duoc

| Thong so | Gia tri RL (Switch stage) | Gia tri Final (Hybrid) |
|---|---|---|
| Ty le thanh cong (SR) | 0.0% | **53.0%** |
| Thoi gian trung binh | 4.565s | 56.354s |
| So va cham trung binh | 68.36 | 3.56 |
| Sum of Cost | N/A | 999.679 |

## 2. Nhan Xet Chuyen Mon

1. **RL hieu qua nhanh:** Chi mat 4.5 giay de RL thuc hien cac buoc di chuyen hop tac ban dau. 
2. **Ty le thanh cong 53%:** Day la muc trung binh tren map mat do agent cao (60 agent tren o 10x10 la rat chat choi).
3. **Diem yeu:** RL chua the giai quyet triet de 100% va cham ma van can LNS2 (SIPP) de don dep giai doan cuoi.

## 3. Du Kien So Sanh (Baseline)

Can chay tiep cau hinh LNS2 Pure (khong RL) tren cung bo map nay de do dac:
- Thoi gian (Runtime) cua LNS2 Pure co lau hon 56s khong?
- Ty le thanh cong cua LNS2 Pure co thap hon 53% khong?

---
*Ghi chu: Ket qua nay duoc chay voi model weights download tu Dropbox cua tac gia.*
