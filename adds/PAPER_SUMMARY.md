# Tom Tat Paper: LNS2+RL

**Paper:** LNS2+RL: Combining Multi-Agent Reinforcement Learning with Large Neighborhood Search in Multi-Agent Path Finding

**Tac gia:** Yutong Wang, Tanishq Duhan (NUS), Jiaoyang Li (CMU), Guillaume Sartoretti (NUS)

**Hoi nghi:** AAAI-25 (The 39th AAAI Conference on Artificial Intelligence, 2025)

**Code:** https://github.com/marmotlab/LNS2-RL

---

## 1. Bai Toan MAPF

**Multi-Agent Path Finding (MAPF):** Tim duong di khong xung dot cho nhieu robot tren luoi 2D.

- Moi agent co vi tri xuat phat (start) va dich (goal)
- Moi buoc: di chuyen sang o ke ben hoac dung yen
- 2 loai xung dot:
  - **Vertex collision:** 2 agent o cung 1 o tai cung thoi diem
  - **Swapping collision:** 2 agent doi cho cho nhau
- Chi tieu danh gia:
  - **Success Rate (SR):** ty le giai thanh cong (0 collision)
  - **Sum of Costs (SoC):** tong so buoc cua tat ca agents
  - **Colliding Pairs (CP):** so cap agent con xung dot

---

## 2. Cac Thuat Toan Nen Tang

### 2.1 LNS2 (Li et al., AAAI 2022)

LNS2 la thuat toan Large Neighborhood Search cho MAPF:

```
Buoc 1: Tao paths ban dau bang PP+SIPPS (co the co collision)
Buoc 2: Lap lai cho den het collision hoac het thoi gian:
   a. Chon nhom agents can replan (Adaptive Neighborhood Selection)
      - 3 strategies: Target-based, Collision-based, Random
      - Trong so duoc dieu chinh tu dong (ALNS)
   b. Replan nhom do bang PP+SIPPS
   c. Neu ket qua tot hon (it CP hon) -> chap nhan
   d. Neu khong -> giu nguyen paths cu
```

**Uu diem LNS2:** Nhanh, scalable toi hang ngan agents
**Nhuoc diem LNS2:** PP+SIPPS tao nhieu collision trong cac task kho

### 2.2 PP+SIPPS

- **PP (Prioritized Planning):** Xep hang agents, plan tuan tu. Agent sau phai tranh agent truoc.
- **SIPPS (Safe Interval Path Planning with Soft Constraints):** Tim duong cho 1 agent, tranh hard obstacles (tuong), giam thieu va cham voi soft obstacles (agents khac da co path).

**Han che:** Cac agent co uu tien thap bi ep phai di duong xau, khong co su hop tac.

### 2.3 MARL (Multi-Agent Reinforcement Learning)

- Moi agent co RL policy rieng, quan sat moi truong cuc bo
- Co kha nang hop tac tot hon PP
- **Han che:** Cham hon ~7 lan so voi PP+SIPPS; giam hieu suat khi so agents khac voi luc train

---

## 3. Thuat Toan LNS2+RL (De Xuat Chinh)

### 3.1 Y Tuong Cot Loi

> Ket hop LNS2 + MARL: dung MARL o giai doan dau (kho), chuyen sang PP+SIPPS o giai doan sau (de).

```
Giai doan dau (nhieu collision):
  - Dung MARL de replan → it collision hon PP+SIPPS (giam 73.7%)
  - Cham hon 7 lan nhung CHAT LUONG cao hon

Giai doan sau (it collision):
  - Tu dong chuyen sang PP+SIPPS → nhanh hon
  - Don dep cac collision con lai
```

### 3.2 Luong Xu Ly Chi Tiet (Algorithm 1)

```
Input: Bai toan MAPF voi m agents

1. P = PP+SIPPS(I)                    // Tao paths ban dau (co collision)
2. Q = []                              // Queue theo doi hieu qua MARL vs PP
3. t_m = max(|p_i|)                   // Makespan
   t_l = d_l * t_m                    // Gioi han timestep cho MARL
   t_h = d_h * t_m                    // Gioi han do dai path toi da

4. WHILE con collision va chua het thoi gian:

   4a. Chon nhom 8 agents (A_s) bang Adaptive Selection (giong LNS2)
       Xoa paths cua chung khoi P

   4b. NEU nen dung MARL (|Q| < mu hoac Q_trung_binh > rho):
       
       // Buoc 1: MARL replan
       P_rl, P_hat = MARLPlanner(I, P\P-, A_s, t_l)
       
       // Buoc 2: Agent chua den goal -> PP+SIPPS bo sung
       A_r = {agent chua den goal}
       P_rl = PP+SIPPS(P_rl, A_r, t_l)
       
       // Buoc 3: Path qua dai -> thay bang PP+SIPPS
       A_h = {agent co |path| >= t_h}
       P_rl = PP+SIPPS(P_rl, A_h, 0)
       
       // Buoc 4: Cap nhat Q (MARL tot hon hay kem hon PP?)
       Q.append(0 neu CP(P_rl) >= CP(P_hat), 1 neu nguoc lai)
       
       // Buoc 5: Chap nhan neu giam CP
       NEU CP(P\P- ∪ P_rl) <= CP(P): P = P\P- ∪ P_rl

   4c. NEU KHONG (da chuyen sang PP+SIPPS):
       P_hat = PP+SIPPS(I, P\P-, A_s)
       NEU CP(P\P- ∪ P_hat) <= CP(P): P = P\P- ∪ P_hat

5. RETURN P
```

### 3.3 Co Che Chuyen Doi MARL → PP+SIPPS

- Duy tri queue Q (kich thuoc mu) ghi lai: MARL tot hon PP hay khong
- **Dung MARL khi:** |Q| < mu (chua du data) HOAC trung binh Q > rho (MARL con hieu qua)
- **Chuyen sang PP+SIPPS khi:** trung binh Q < rho (MARL khong con loi the)
- Mot khi chuyen sang PP+SIPPS → **KHONG quay lai** MARL

---

## 4. Mo Hinh MARL

### 4.1 Observation (Dau Vao Cho Moi Agent)

**Vector 8 phan tu:**

| # | Noi dung |
|---|---|
| 1-2 | Khoang cach toi goal (x, y normalized) |
| 3 | Khoang cach Euclidean toi goal |
| 4 | Ty le CP cua MARL so voi SIPPS |
| 5 | Ty le timestep hien tai / episode length |
| 6 | Ty le timestep / max length cua P_hat |
| 7 | Ty le agents da den goal |
| 8 | Action truoc do |

**31 ma tran 2D (9x9 FOV):**

| Nhom | Ma tran | Mo ta |
|---|---|---|
| Tu paper truoc | 4 | Obstacles, agents khac, goals, goal rieng |
| Tu paper truoc | 4 | Heuristic Dijkstra (4 huong di chuyen) |
| Reference path | 1 | SIPPS map (cells tren duong SIPPS, t-15 den t+15) |
| Tranh va cham | 9 | Vi tri soft obstacles tu t den t+8 |
| Tranh va cham | 1 | Occupancy duration map |
| Tranh va cham | 1 | Blank duration map |
| Du doan | 5 | Predicted positions cua agents khac (t+1 den t+5) |
| Giam tac nghen | 1 | Cell utilization map |
| Giam tac nghen | 4 | Direction utilization maps (4 huong) |
| Vi tri | 1 | Local agent positions |
| Vi tri | 1 | Observable agents' goals |
| **Tong** | **31** | |

### 4.2 Action Space

5 actions: `{Stay, Up, Down, Left, Right}`
Chi nhung actions hop le (khong di vao tuong/ngoai map) moi duoc chon.

### 4.3 Reward (Phan Thuong)

| Tinh huong | Reward |
|---|---|
| Di chuyen / dung yen (chua den goal) | -0.4 den -0.6 (tang theo do kho) |
| Dung yen tai goal | 0.0 |
| Vuot qua max length cua P_hat | -0.2 |
| Quay lai vi tri truoc | -0.4 |
| Va cham voi obstacles | -1.5 |
| Tranh tac nghen | Cong thuc (2) |
| Lech khoi duong SIPPS | Cong thuc (1) |

### 4.4 Kien Truc Mang

```
Input: 4 frames x 31 channels x 9x9 (thoi gian t-3 den t)
   |
   v
ConvLSTM (input=31, hidden=64, kernel=3x3)
   |-- Bat temporal dependencies (4 timesteps)
   |
   v
Concat(ConvLSTM_output, current_obs) → 31+64 = 95 channels
   |
   v
ResNet Block 1: Conv3x3 → ReLU → Conv3x3 + Residual → 256 channels
   |
   v
ResNet Block 2: Conv3x3 stride=2 → ReLU → Conv3x3 + Residual → 480 channels
   |
   v
AdaptiveAvgPool(1,1) → Flatten → LayerNorm → 480-dim
   |
   +-- Vector input (8-dim) → FC → ReLU → LayerNorm → 32-dim
   |
   v
Concat(480, 32) = 512-dim
   |
   v
FC → FC → Residual → LayerNorm → 512-dim
   |
   v
LSTM Cell (512 → 512) → memories
   |
   +-→ Policy Head: FC(512, 5) → Softmax → xac suat 5 actions
   +-→ Value Head: FC(512, 1) → gia tri trang thai
   +-→ Invalid Action Head: Sigmoid → xac suat action khong hop le
```

### 4.5 Training

- **Thuat toan:** PPO (Proximal Policy Optimization)
- **Loss:** L = w_v * L_critic + w_pi * L_actor + w_invalid * L_invalid - w_e * L_entropy
- **Weight sharing:** Cung 1 model cho tat ca agents (homogeneous team)
- **Neighborhood size luc train: 8 agents** (co dinh)

**Curriculum Learning (2 giai doan):**

```
Giai doan 1: Tu de den kho
  - Tang dan ty le obstacles
  - Tang dan so agents tong
  - Giam dan off-route penalty (alpha)
  - Tang dan action cost
  - Bang dau moi do kho: dung imitation learning (behavior cloning tu ODrM*)
  - Agents duoc chon ngau nhien (khong dung ALNS)

Giai doan 2: Mo phong thuc te
  - Setup giong het LNS2+RL khi chay that
  - Dung ALNS de chon agents
  - Cap nhat paths giong LNS2+RL
```

---

## 5. Ket Qua Thuc Nghiem

### 5.1 Cac Map Test

| Map | Kich thuoc | Obstacle | Diem noi bat |
|---|---|---|---|
| Random-small | 10x10 | 17.5% | Map nho, don gian |
| Random-medium | 25x25 | 17.5% | Map trung binh |
| Random-large | 50x50 | 17.5% | Map lon |
| Empty | 25x25 | 0% | Khong co obstacle |
| Maze | 25x25 | ~cao | Cau truc phuc tap |
| Room | 25x25 | ~cao | Nhieu phong nho |
| Warehouse | 25x25 | ~cao | Mo phong kho hang |

### 5.2 So Sanh Voi Cac Thuat Toan Khac

| Thuat toan | Loai | Uu diem | Nhuoc diem |
|---|---|---|---|
| **LNS2+RL** | LNS + MARL | SR cao nhat tren map phuc tap | Chay cham hon LNS2 |
| LNS2 | LNS | Nhanh, scalable | Nhieu CP tren map kho |
| LaCAM | Search | SR 100% tren empty map | 0% SR tren maze/room/warehouse |
| EECBS | Bounded-suboptimal | SoC tot nhat | 0% SR tren hau het tasks |
| SCRIMP | Pure MARL | | Kem nhat ca SR va SoC |

### 5.3 Ket Qua Noi Bat

**LNS2+RL vs LNS2:**
- SR: **Bang hoac cao hon** tren hau het tasks
- CP: **Giam 26.3%** so voi LNS2 (random-small, 65% density)
- SoC: Chi tang **1.03%** trung binh (danh doi chap nhan duoc)

**LNS2+RL vs LaCAM:**
- Map phuc tap (maze, room, warehouse): LNS2+RL **100% SR** vs LaCAM **0% SR**
- Map don gian (empty): LaCAM tot hon

**MARL vs PP+SIPPS (replanning tasks):**

| Chi tieu | MARL so voi PP+SIPPS |
|---|---|
| Collisions | **Giam 73.7%** |
| Colliding Pairs | Giam 14.6% |
| Sum of Cost | Tang 35% |
| Thoi gian | Cham hon 7 lan |

> MARL tao paths chat luong cao hon rat nhieu (it collision), nhung cham hon.
> Day chinh la ly do ket hop: MARL (giai doan kho) + PP (giai doan de).

### 5.4 Real-World Experiment

- Test voi 90 virtual + 10 real robots trong moi truong warehouse
- Su dung Action Dependency Graph (ADG) de xu ly sai so thuc te
- Ket qua: Agents den dich khong va cham

---

## 6. Ket Luan Va Y Nghia

### Dong Gop Chinh

1. **LNS2+RL:** Ket hop MARL + LNS2 mot cach hieu qua
2. **Adaptive switching:** Tu dong chuyen giua MARL va PP+SIPPS
3. **Completeness:** Dung PP+SIPPS bo sung khi MARL khong hoan thanh
4. **Scalability:** Luon replan 8 agents → scale toi hang ngan agents
5. **Generalization:** Train tren random maps, test tren maze/room/warehouse → van tot

### Y Nghia Cho Do An

- Project hien tai **da co code** cua LNS2+RL (https://github.com/marmotlab/LNS2-RL)
- C++ core (LNS2, SIPP, PathTable) **da duoc build**
- Python RL (Model, MAPFEnv, ConvLSTM) **da co code**
- Can: **model weights** (file `./final/net_checkpoint.pkl`) de chay duoc phan RL
- Neu khong co weights: van co the benchmark LNS2 pure va phan tich thuat toan

---

## 7. Bang Doi Chieu Code vs Paper

| Khai niem trong Paper | File trong Project | Ghi chu |
|---|---|---|
| PP+SIPPS | `lns2/SIPP.cpp` | Single-agent path planner |
| LNS2 framework | `lns2/mylns2.cpp` | Phan init_pp, rest_lns, select_and_sipps |
| Adaptive Selection (3 strategies) | `mylns2.cpp` L266-445 | Target/Collision/Random + ALNS weights |
| MARL Policy | `net.py` (Net class) | ConvLSTM + ResNet + LSTM |
| ConvLSTM | `convlstm.py` | Temporal feature extraction |
| RL Environment (PMDO) | `mapf_env/mapf_env.cpp` | 31 channels observation, joint_step |
| Observation vector (8 elements) | `mapf_env.cpp` L346-360 | all_vector matrix |
| 31 observation channels | `mapf_env.cpp` L175-361 | observe() function |
| PPO Training | **KHONG CO** | Chi co evaluation code |
| Evaluation | `multi_eval.py` | Chay LNS2+RL voi Ray |
| Adaptive switching (Q queue) | `multi_eval.py` L95-104 | adaptive_pair_win |
| Curriculum Learning | **KHONG CO** | Chi co inference |

---

*Tom tat boi: AI Assistant*
*Nguon: AAAI-25 Paper, 2025*
