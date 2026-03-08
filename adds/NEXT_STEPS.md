# Cac Buoc Tiep Theo (Khi Chua Co Model Weights)

*Cap nhat: 2026-03-07*

---

## Tinh Huong Hien Tai

- LNS2 C++ da build va chay duoc
- Viewer (`lns2_viewer.py`) hoat dong tot voi LNS2 pure
- **CHUA co model weights** (`./final/net_checkpoint.pkl`) de chay RL
- **CHUA co training code** de tu train model

---

## Viec Co The Lam Ngay (Khong Can Model Weights)

### 1. Benchmark LNS2 Pure Tren Nhieu Map

Chay LNS2 (khong RL) tren cac map khac nhau, thu thap so lieu lam baseline.

```bash
# Chay viewer voi cac cau hinh khac nhau
python3 tools/lns2_viewer.py --map Map/den312d_map3.map --agents 10
python3 tools/lns2_viewer.py --map Map/den312d_map3.map --agents 20
python3 tools/lns2_viewer.py --map Map/den312d_map3.map --agents 30

python3 tools/lns2_viewer.py --map Map/den520d_map4.map --agents 10
python3 tools/lns2_viewer.py --map Map/den520d_map4.map --agents 20

# Voi map khac (neu co)
python3 tools/lns2_viewer.py --map Map/lak303d_map1.map --agents 15
```

Thu thap va ghi lai:
- Success (co giai duoc khong)
- Makespan (so buoc cua agent cham nhat)
- Collisions (so xung dot con lai)
- Runtime (thoi gian chay)
- So iterations

> Ghi vao file CSV hoac bang trong bao cao. Day la **baseline** de sau nay so sanh voi LNS2+RL.

### 2. Viet Script Tu Dong Benchmark

Tao `tools/benchmark_lns2.py` de tu dong chay nhieu cau hinh va xuat ket qua:

```python
# Y tuong:
maps = ["den312d_map3.map", "den520d_map4.map"]
agent_counts = [10, 20, 30, 40, 50]
repeats = 5  # chay 5 lan lay trung binh

for map_file in maps:
    for n_agents in agent_counts:
        for trial in range(repeats):
            # Chay LNS2, thu thap metrics
            # Ghi ra CSV
```

### 3. Doc Va Hieu Ky Paper LNS2+RL

Links:
- LNS2: https://arxiv.org/pdf/2203.07846
- Repo goc: https://github.com/Jiaoyang-Li/MAPF-LNS2.git

Doc ky de hieu:
- RL dung nhu the nao trong pipeline?
- Training procedure ra sao?
- Observation/Action/Reward design?
- Thuc nghiem tren nhung map nao?

> Viet 1-2 trang tom tat paper vao bao cao do an.

### 4. Hieu Code RL Da Co

Doc ky cac file sau (khong can model weights):

| File | Noi dung can hieu |
|---|---|
| `multi_eval.py` | Luong chay evaluation LNS2+RL |
| `mapf_gym.py` | RL environment: _global_reset, _local_reset, joint_step |
| `model.py` | Cach model inference (eval, restep) |
| `net.py` | Kien truc mang (ConvLSTM + ResNet + LSTM) |
| `convlstm.py` | Convolutional LSTM cell |
| `alg_parameters.py` | Hyperparameters (FOV=9, channels=31, net_size=512) |
| `mapf_env/mapf_env.cpp` | C++ env: observation 31 channels, joint_move |

> Ve so do kien truc mang va pipeline vao bao cao.

### 5. Fix Code Bi Hong

Sau khi xoa `map_loader_interactive.py` va `visualize_lns2.py`, mot so file bi hong import:

```bash
# Kiem tra:
python3 -c "import ast; ast.parse(open('tools/demo_lns2_full.py').read())"
python3 -c "import ast; ast.parse(open('tools/video_record.py').read())"
```

Can sua hoac danh dau deprecated cac file nay.

### 6. Chuan Bi Cau Truc Bao Cao Do An

```
Bao Cao Do An
├── Chuong 1: Gioi Thieu
│   ├── Bai toan MAPF la gi
│   ├── Ung dung thuc te (kho hang, giao thong, robot)
│   └── Muc tieu do an
│
├── Chuong 2: Co So Ly Thuyet
│   ├── 2.1 Dinh nghia MAPF
│   ├── 2.2 Thuat toan LNS2 (Destroy + Repair)
│   ├── 2.3 SIPP (Safe Interval Path Planning)
│   ├── 2.4 RL trong MAPF (neu co)
│   └── 2.5 ALNS (Adaptive Large Neighborhood Search)
│
├── Chuong 3: Thiet Ke He Thong
│   ├── 3.1 Kien truc tong the (so do)
│   ├── 3.2 Module LNS2 C++
│   ├── 3.3 Module Viewer Python
│   ├── 3.4 Module RL (neu co)
│   └── 3.5 Giao dien nguoi dung
│
├── Chuong 4: Thuc Nghiem
│   ├── 4.1 Moi truong thuc nghiem
│   ├── 4.2 Cac map su dung
│   ├── 4.3 Ket qua LNS2 pure (baseline)
│   ├── 4.4 Ket qua LNS2+RL (neu co)
│   └── 4.5 So sanh va phan tich
│
└── Chuong 5: Ket Luan
    ├── Ket qua dat duoc
    ├── Han che
    └── Huong phat trien
```

---

## Cach Kiem Model Weights

### Cach 1: Tim tren GitHub goc

```bash
# Clone repo goc
git clone https://github.com/Jiaoyang-Li/MAPF-LNS2.git /tmp/MAPF-LNS2-original

# Tim model weights
find /tmp/MAPF-LNS2-original -name "*.pkl" -o -name "*.pth" -o -name "*.pt"

# Xem README co link download khong
cat /tmp/MAPF-LNS2-original/README.md
```

### Cach 2: Tim paper goc va supplementary materials

- Kiem tra paper co link Google Drive/Dropbox cho pretrained model khong
- Lien he tac gia qua email (thuong ghi tren paper)

### Cach 3: Tu train (phuong an cuoi)

- Can tim hoac viet training code (hien chua co trong project)
- Can GPU manh (toi thieu GTX 1060, khuyen nghi RTX 3060+)
- Thoi gian train: co the mat vai ngay

### Cach 4: Lam do an KHONG can RL

> Neu khong tim duoc model weights, van co the lam do an chi voi LNS2 pure:
> - Phan tich thuat toan LNS2 chi tiet
> - Benchmark tren nhieu map/agents
> - So sanh 3 destroy heuristics (Target, Collision, Random)
> - Toi uu parameters (time_limit, local_agents, seed)
> - Visualization va demo

---

## Thu Tu Uu Tien

| STT | Viec | Thoi gian | Do kho |
|---|---|---|---|
| 1 | Doc paper LNS2, viet tom tat | 2-3 ngay | De |
| 2 | Fix code bi hong | 1 ngay | De |
| 3 | Benchmark LNS2 pure (thu cong) | 2-3 ngay | De |
| 4 | Viet script benchmark tu dong | 2-3 ngay | Trung binh |
| 5 | Hieu code RL (doc + ve so do) | 3-5 ngay | Trung binh |
| 6 | Tim model weights | Song song | Khong chac |
| 7 | Chuan bi cau truc bao cao | 1-2 ngay | De |
| 8 | Tich hop RL (neu co weights) | 1-2 tuan | Kho |

> **Nen lam 1 → 2 → 3 → 7 truoc. Cac buoc nay KHONG can model weights.**

---

*Ghi chu: File nay cap nhat khi co tien trien moi.*
