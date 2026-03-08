# Huong Dan Do An Tot Nghiep: LNS2-RL cho MAPF

## Muc Luc

1. [Danh Gia Tong The Project](#1-danh-gia-tong-the-project)
2. [Phan Tich Kien Truc Hien Tai](#2-phan-tich-kien-truc-hien-tai)
3. [Vai Tro cua RL Trong Project](#3-vai-tro-cua-rl-trong-project)
4. [Huong Di 1: Tich Hop RL vao Viewer](#4-huong-di-1-tich-hop-rl-vao-viewer)
5. [Huong Di 2: CUDA/Song Song Toi Uu LNS2](#5-huong-di-2-cudasong-song-toi-uu-lns2)
6. [Huong Di 3: RL Huan Luyen Chinh Sach Destroy](#6-huong-di-3-rl-huan-luyen-chinh-sach-destroy)
7. [De Xuat Huong Di Phu Hop Nhat](#7-de-xuat-huong-di-phu-hop-nhat)
8. [Sai Sot va Bo Sung](#8-sai-sot-va-bo-sung)
9. [Ke Hoach Thuc Hien](#9-ke-hoach-thuc-hien)
10. [Tai Lieu Tham Khao](#10-tai-lieu-tham-khao)

---

## 1. Danh Gia Tong The Project

### 1.1 Project nay la gi?

Day la mot he thong giai bai toan **Multi-Agent Path Finding (MAPF)** su dung ket hop:
- **LNS2** (Large Neighborhood Search 2): thuat toan tim duong co ban viet bang C++
- **RL** (Reinforcement Learning): mang neural network (ConvLSTM + ResNet) dieu khien agents cuc bo
- **SIPP** (Safe Interval Path Planning): thuat toan single-agent planning

Paper goc: "Anytime Multi-Agent Path Finding via Large Neighborhood Search" ket hop voi RL-based local replanning.

### 1.2 Hien trang

| Thanh phan | Trang thai | Ghi chu |
|---|---|---|
| LNS2 C++ core (`lns2/mylns2.cpp`) | ✅ Da build, chay duoc | 813 dong C++ |
| MAPF Environment (`mapf_env/mapf_env.cpp`) | ✅ Da build | 529 dong C++, RL env |
| Neural Network (`net.py`, `convlstm.py`) | ✅ Co model | ConvLSTM + ResNet, 31 channels |
| RL Evaluation (`multi_eval.py`) | ✅ Co code | Can model weights (`./final/`) |
| Viewer (`tools/lns2_viewer.py`) | ✅ Hoat dong tot | CHI chay LNS2, CHUA co RL |
| Model Weights (`./final/`) | ❌ KHONG CO | Da kiem tra: khong ton tai, can download |
| Training Code | ❌ KHONG CO | Chi co evaluation, khong co training |

### 1.3 Nhan xet chung

**Diem manh:**
- Pipeline LNS2 pure da hoan chinh: doc map → sinh agents → chay thuat toan → visualization
- Code C++ chay duoc qua pybind11
- Co san 100 eval maps (`maps_60_10_10_0.175/`)
- Viewer truc quan, ho tro zoom/pan/animation/recording

**Diem yeu nghiem trong:**
- RL DUA CHUA DUOC SU DUNG trong viewer hien tai
- Chi chay LNS2 thuan tuy (goi `rest_lns()`)
- Phan RL (`multi_eval.py` + `mapf_gym.py`) la MOT HE THONG TACH BIET, chua ket noi vao viewer
- Co the THIEU model weights da train (`./final/net_checkpoint.pkl`)

---

## 2. Phan Tich Kien Truc Hien Tai

### 2.1 Luong xu ly LNS2 (hien tai trong viewer)

```
Map File (.map)
    |
    v
read_map_file() --> grid[][]
    |
    v
generate_random_agents() --> agents[{start, goal}]
    |
    v
grid_to_obstacle_map() --> obs_map (0/1)
    |
    v
MyLns2(seed, obs_map, starts, goals, N, H, W)
    |
    v
init_pp()  -->  Prioritized Planning (tat ca agents)
    |             |
    |             v
    |        collision_pairs == 0?  --> YES: Done!
    |             |
    |             NO
    |             v
rest_lns(local_agents=8, time_limit=30s)
    |
    |   Vong lap:
    |   1. chooseDestroyHeuristicbyALNS()
    |      - TARGET_BASED / COLLISION_BASED / RANDOM_BASED
    |   2. generateNeighbor*() --> chon nhom agents can replan
    |   3. rest_runPP() --> replan voi SIPP
    |   4. Cap nhat collision_graph, destroy_weights
    |
    v
vector_path --> paths cho tat ca agents
```

### 2.2 Luong xu ly LNS2+RL (trong multi_eval.py - CHUA su dung)

```
Load map + agents tu file .npy
    |
    v
MyLns2.init_pp() --> Initial paths (co collision)
    |
    v
MapfEnv._global_reset()  --> Tao RL environment
    |
    v
VONG LAP CHINH (while time < GLOBAL_TIME_LIMIT):
    |
    |-- _local_reset(LOCAL_N_AGENTS=8)
    |     |-> select_and_sipps() --> Chon nhom agents, chay SIPP
    |     |-> Tao observation (31 channels, 9x9 FOV)
    |
    |-- RL Agent dieu khien LOCAL agents:
    |     |-> Model.eval(obs, vector, valid_actions, hidden_state)
    |     |-> Dua ra action cho moi agent (5 actions: stay/up/down/left/right)
    |     |-> MapfEnv.joint_step(actions)
    |     |
    |     |-- Kiem tra:
    |         - new_collisions > old_collisions? --> STOP, revert
    |         - Tat ca den goal? --> STOP, accept
    |         - timestep >= switch_len? --> replan voi SIPP
    |
    |-- adaptive_pair_win < THRESHOLD? --> SWITCH sang LNS2 pure
    |     |-> follow_lns() --> Chay rest_lns() cho thoi gian con lai
    |
    v
Ket qua: success, makespan, sum_of_cost
```

### 2.3 So sanh hai luong

| Khia canh | LNS2 Pure (viewer) | LNS2+RL (multi_eval) |
|---|---|---|
| Input | .map files | .npy files (da pre-process) |
| Replan method | SIPP only | RL agent + SIPP fallback |
| Destroy heuristic | ALNS (3 strategies) | RL chon local agents |
| Quality | Tot nhung cham | Nhanh hon, co the tot hon |
| Training | Khong can | Can model weights |

---

## 3. Vai Tro cua RL Trong Project

### 3.1 RL lam gi chinh xac?

RL KHONG thay the toan bo LNS2. RL chi lam mot viec:

> **RL dieu khien cuc bo mot nhom nho agents (8 agents) de di chuyen chung sao cho giam collision, thay vi dung SIPP de replan.**

Cu the:
1. LNS2 chon nhom agents can replan (destroy phase)
2. **Thay vi SIPP**, RL agent quan sat 31 channels (9x9 FOV) va dua ra 5 actions
3. Cac agents di chuyen theo RL policy
4. Neu ket qua tot hon → accept, neu khong → reject va dung SIPP

### 3.2 Observation Space (31 channels, 9x9)

```
Channel  0-8:   Dynamic position maps (9 time slices)
Channel  9:     Local agent positions (normalized)
Channel  10:    Goal map
Channel  11:    Visible agents' goal map
Channel  12:    Obstacle map
Channel  13-16: Heuristic guide maps (4 directions)
Channel  17:    SIPP path map
Channel  18:    Blank time map
Channel  19:    Occupy time map
Channel  20:    Space utilization (vertex)
Channel  21-25: Space utilization (5 actions)
Channel  26-30: Next step prediction maps (k_steps=5)
```

### 3.3 Action Space

5 actions: `{0: Stay, 1: Up, 2: Down, 3: Left, 4: Right}`

### 3.4 Network Architecture

```
Input: obs (B, T=4, C=31, 9, 9) + vector (B, 8)
   |
   v
ConvLSTM(C=31, hidden=64, kernel=3x3, layers=1) --> temporal features
   |
   v
ResNet Block 1 (C=31+64 -> 256, 3x3 conv x2, residual)
   |
   v
ResNet Block 2 (256 -> 480, 3x3 conv x2, stride=2, residual)
   |
   v
AdaptiveAvgPool -> flatten -> LayerNorm --> 480-dim
   |
   +-- FC(8 -> 32) + ReLU + LayerNorm --> 32-dim (goal vector)
   |
   v
Concat(480, 32) = 512-dim
   |
   v
FC -> FC -> Residual -> LayerNorm --> 512-dim
   |
   v
LSTM Cell(512, 512) --> memories
   |
   +--> Policy Head: FC(512, 5) + Softmax --> action probabilities
   +--> Value Head: FC(512, 1) --> state value
```

---

## 4. Huong Di 1: Tich Hop RL vao Viewer

### 4.1 Mo ta

Them che do "LNS2+RL" vao `lns2_viewer.py`, cho phep so sanh truc quan giua LNS2 pure va LNS2+RL.

### 4.2 Cach thuc hien

```python
# Them vao lns2_viewer.py:

class RLRunner:
    """Wrapper de chay LNS2+RL pipeline"""
    
    def __init__(self, grid, agents, device='cuda'):
        self.model = Model(0, device)
        self.model.network.load_state_dict(
            torch.load('./final/net_checkpoint.pkl', map_location=device)['model']
        )
        self.env = MAPFEnv(0, PAIR_WIN_PROB_LEN)
        # ... setup environment
    
    def run(self, time_limit=100):
        """Chay LNS2+RL va tra ve paths"""
        # ... logic tuong tu multi_eval.py
        return paths, metrics
```

### 4.3 Thach thuc

- Can model weights (`./final/net_checkpoint.pkl`) - CHUA CHAC CO
- Multi_eval su dung .npy format, viewer su dung .map format → can bridge
- MAPFEnv can paths tu LNS2 init_pp() lam input → phai chay LNS2 truoc
- RL model can GPU (CUDA) → co the cham tren may yeu

### 4.4 Danh gia

| Tieu chi | Diem |
|---|---|
| Do kha thi | ⭐⭐⭐ (3/5) - Phu thuoc model weights |
| Gia tri khoa hoc | ⭐⭐⭐⭐ (4/5) - So sanh truc quan LNS2 vs RL |
| Do khó | ⭐⭐⭐ (3/5) - Can hieu RL pipeline |
| Phu hop DATN | ⭐⭐⭐⭐ (4/5) |

---

## 5. Huong Di 2: CUDA/Song Song Toi Uu LNS2

### 5.1 Mo ta

Toi uu hieu nang LNS2 bang CUDA hoac OpenMP de tang toc cac thao tac tren map lon.

### 5.2 Cac diem co the song song hoa

#### A. Collision Detection (Hieu qua TRUNG BINH)

```cpp
// Hien tai: Duyet tuan tu O(paths * timesteps)
// mylns2.cpp: updateCollidingPairs() - Line 53-108

// CUDA: Moi thread kiem tra 1 cap agent
__global__ void detectCollisions(
    int* paths, int num_agents, int makespan,
    int* collision_pairs, int* num_collisions
) {
    int tid = blockIdx.x * blockDim.x + threadIdx.x;
    int agent_i = tid / num_agents;
    int agent_j = tid % num_agents;
    if (agent_i >= agent_j) return;
    
    for (int t = 0; t < makespan; t++) {
        if (paths[agent_i * makespan + t] == paths[agent_j * makespan + t]) {
            atomicAdd(num_collisions, 1);
            // Store collision pair...
        }
    }
}
```

**Van de:** So luong agents thuong nho (60-200), khong du lon de CUDA hieu qua. Overhead cua kernel launch co the > thoi gian tiet kiem.

#### B. Path Table Operations (Hieu qua THAP)

```cpp
// Hien tai: PathTable.insertPath() / deletePath()
// Day la thao tac sequential tren shared data structure
// Kho song song hoa vi data dependency
```

#### C. SIPP findPath() - Song Song Multi-Agent (Hieu qua CAO)

```cpp
// Hien tai: runPP() chay SIPP tuan tu cho tung agent
// mylns2.cpp Line 223-246

// OpenMP: Chay nhieu SIPP instances dong thoi
// NHUNG: Can ConstraintTable rieng cho moi agent
#pragma omp parallel for
for (int i = 0; i < neighbor_size; i++) {
    int id = shuffled_agents[i];
    ConstraintTable local_ct(instance.num_of_cols, instance.map_size, &path_table);
    agents[id].path = agents[id].path_planner->findPath(local_ct);
}
// VAN DE: Path cua agent A anh huong ConstraintTable cua agent B
// --> Khong the song song hoa don gian!
```

#### D. Obstacle Map + Heuristic Preprocessing (Hieu qua CAO)

```cpp
// Tinh toan heuristic (BFS/Dijkstra) cho moi goal position
// Day LA diem tot nhat de song song hoa!

// OpenMP:
#pragma omp parallel for
for (int agent = 0; agent < num_agents; agent++) {
    compute_heuristic(grid, goal_positions[agent], heuristic_maps[agent]);
}

// CUDA:
// Moi block tinh BFS cho 1 goal position
// Moi thread trong block xu ly 1 node cua BFS
```

### 5.3 Kien truc song song thuc te

```
                    CPU (Host)
                    |
      +-----------+-----------+
      |                       |
  LNS2 Main Loop         GPU (Device)
  (Sequential)            |
      |              +----+----+
      |              |         |
      +-- init_pp() -+-> CUDA: Heuristic BFS (song song N agents)
      |              |
      |              +-> CUDA: Collision detection (song song N^2 pairs)
      |
      +-- rest_lns() (vong lap chinh)
            |
            +-- generateNeighbor*() [CPU - it tinh toan]
            |
            +-- rest_runPP() [CPU - SIPP tuan tu, kho song song]
            |
            +-- updateCollidingPairs() [co the GPU]
```

### 5.4 Danh gia

| Tieu chi | Diem |
|---|---|
| Do kha thi | ⭐⭐ (2/5) - SIPP kho song song, ROI thap |
| Gia tri khoa hoc | ⭐⭐⭐ (3/5) - Co nhung khong dot pha |
| Do kho | ⭐⭐⭐⭐⭐ (5/5) - Can hieu C++/CUDA sau |
| Phu hop DATN | ⭐⭐ (2/5) - Qua kho, it ket qua ro rang |

### 5.5 CANH BAO

> **CUDA cho LNS2/SIPP la KHONG PHU HOP cho do an tot nghiep.**
> 
> Ly do:
> - SIPP la thuat toan A* tren graph → can troi, kho song song hoa
> - So luong agents (60-200) qua nho de CUDA hieu qua
> - Map size (65x81 den 642x578) cung khong du lon
> - Thoi gian implement + debug CUDA kernel > loi ich thu duoc
> - PathTable la shared mutable data structure → race conditions

---

## 6. Huong Di 3: RL Huan Luyen Chinh Sach Destroy

### 6.1 Mo ta

Thay vi dung ALNS (roulette wheel) de chon destroy heuristic, dung RL de hoc chinh sach chon:
- Chon nhom agents nao de replan?
- Chon COLLISION_BASED hay TARGET_BASED hay RANDOM_BASED?
- Kich thuoc neighborhood bao nhieu?

### 6.2 Formulation

```
State:  (collision_graph, current paths, destroy_weights, runtime_remaining)
Action: (destroy_strategy, neighborhood_size, hoac truc tiep chon agents)
Reward: -delta_collisions (giam collision = reward duong)
        + bonus khi num_collisions == 0
        - penalty khi timeout
```

### 6.3 Thach thuc

- Can training pipeline (HIen tai KHONG CO training code)
- Can nhieu episodes de hoc (tinh toan lon)
- State space phuc tap (collision graph la graph co dinh)
- KHONG CO paper nao da lam dieu nay chinh xac → research moi

### 6.4 Danh gia

| Tieu chi | Diem |
|---|---|
| Do kha thi | ⭐⭐ (2/5) - Can viet training tu dau |
| Gia tri khoa hoc | ⭐⭐⭐⭐⭐ (5/5) - Research moi |
| Do kho | ⭐⭐⭐⭐⭐ (5/5) - Rat kho |
| Phu hop DATN | ⭐⭐ (2/5) - Qua ambitious |

---

## 7. De Xuat Huong Di Phu Hop Nhat

### 7.1 DE XUAT: Ket hop Huong 1 + Benchmark

> **Tich hop RL da co vao viewer, chay benchmark so sanh LNS2 pure vs LNS2+RL tren nhieu maps.**

### 7.2 Ly do

1. **Code RL da co san** (`multi_eval.py`, `mapf_gym.py`, `net.py`) - chi can ket noi
2. **Eval maps da co** (100 files .npy) - co du data test
3. **Gia tri khoa hoc ro rang**: so sanh A vs B voi metrics cu the
4. **Visualization da co** - chi can them che do RL
5. **Kha thi trong thoi gian DATN**

### 7.3 Pipeline de xuat

```
 MAP FILE (.map)                       .NPY FILE (co san)
     |                                      |
     v                                      v
 lns2_viewer.py                        multi_eval.py
     |                                      |
     v                                      v
 [Mode 1: LNS2 Pure]              [Mode 2: LNS2+RL]
     |                                      |
     v                                      v
 CHE DO A:                          CHE DO B:
 Visualization LNS2                 Visualization LNS2+RL
     |                                      |
     +----------------+--------------------+
                      |
                      v
              BENCHMARK REPORT
              - Success rate
              - Makespan (so buoc)
              - Sum of cost
              - Runtime (thoi gian)
              - Collision count
              
              So sanh tren nhieu maps:
              - den312d (nho)
              - lak303d (trung binh)
              - den520d (lon)
```

### 7.4 Deliverables cho DATN

1. **Viewer tich hop** hai che do LNS2 va LNS2+RL
2. **Bang so sanh** metrics tren it nhat 3 maps voi cac so luong agents khac nhau
3. **Bieu do** so sanh performance (makespan, runtime, success rate)
4. **Video demo** animation cho ca hai che do
5. **Bao cao phan tich** khi nao RL tot hon, khi nao kem hon

### 7.5 Cac buoc cu the

```
Buoc 1: Kiem tra model weights (./final/net_checkpoint.pkl)
   |     Neu khong co → can train hoac tim pretrained
   |
Buoc 2: Viet adapter giua .map format va MAPFEnv
   |     - Chuyen grid[][] → obstacle_map numpy
   |     - Tao fix_state, fix_state_dict tu grid
   |
Buoc 3: Tich hop MAPFEnv + Model vao viewer
   |     - Them button "Run LNS2+RL"
   |     - Hien thi ket qua song song voi LNS2 pure
   |
Buoc 4: Chay benchmark tren 3-5 maps, 3-5 so agents
   |     - Ghi lai metrics
   |     - Xuat CSV/JSON
   |
Buoc 5: Viet bao cao + tao bieu do
```

---

## 8. Sai Sot va Bo Sung

### 8.1 Sai sot trong code hien tai

#### A. Thieu kiem tra model weights

```python
# multi_eval.py line 54
path_checkpoint = model_path + "/net_checkpoint.pkl"
self.local_model.network.load_state_dict(
    torch.load(path_checkpoint, map_location=self.local_device)['model']
)
# KHONG co try-except, khong kiem tra file ton tai!
```

#### B. format khong nhat quan

```
Viewer:     agents = [{"id": i, "start": [x,y], "goal": [x,y]}]
                      start/goal dung (x,y) = (col, row)

multi_eval: start_list = [(row, col), ...]
            goal_list = [(row, col), ...]
                        dung (row, col) = (y, x)

LNS2 C++:  start_poss = [(row, col), ...]
            obs_map[row][col]
```

> **CHUYEN DOI TOA DO la nguon loi lon nhat khi tich hop!**

#### C. Da xoa file nhung chua cap nhat imports

```python
# demo_lns2_full.py van import tu file da xoa:
from tools.map_loader_interactive import (
    generate_agents_from_walkable,
    generate_agent_colors,
    draw_map_with_agents,
    run_lns2_on_map
)
# File map_loader_interactive.py DA BI XOA!
```

> **Can sua demo_lns2_full.py hoac coi nhu legacy khong dung.**

#### D. video_record.py import tu file da xoa

```python
# video_record.py line 305
from tools.map_loader_interactive import generate_agent_colors
# File DA BI XOA!
```

### 8.2 Bo sung can thiet

#### A. Kiem tra model weights

```bash
# Chay ngay:
ls -la ./final/net_checkpoint.pkl
# Neu khong co, can:
# 1. Tim nguon pretrained weights (github goc cua paper)
# 2. Hoac tu train (can training code)
```

#### B. Them .gitignore entries

```gitignore
# Them vao .gitignore:
result_record/
tasks/
__pycache__/
*.pyc
*.mp4
*.avi
*.gif
```

#### C. Fix import bi hong

```python
# demo_lns2_full.py - Can cap nhat import hoac danh dau deprecated
# video_record.py - Can sua import generate_agent_colors
```

---

## 9. Ke Hoach Thuc Hien

### Phase 1: Chuan Bi (1-2 tuan)

- [ ] Kiem tra model weights (`./final/`)
- [ ] Kiem tra multi_eval.py chay duoc khong (can GPU)
- [ ] Fix cac import bi hong sau khi xoa files
- [ ] Doc ky paper LNS2+RL de hieu RL pipeline
- [ ] Lam quen voi mapf_env observation (31 channels)

### Phase 2: Tich Hop (2-3 tuan)

- [ ] Viet adapter .map → numpy format cho MAPFEnv
- [ ] Tich hop RL vao viewer (them che do moi)
- [ ] Test voi map nho (den312d, 10 agents)
- [ ] Debug coordinate conversion issues

### Phase 3: Benchmark (1-2 tuan)

- [ ] Chay LNS2 pure tren 3-5 maps x 3-5 so agents
- [ ] Chay LNS2+RL tren cung cac maps
- [ ] Thu thap metrics: success, makespan, cost, runtime
- [ ] Tao bieu do so sanh

### Phase 4: Bao Cao (1-2 tuan)

- [ ] Viet bao cao do an
- [ ] Tao video demo
- [ ] Phan tich ket qua, ket luan
- [ ] Chuan bi slide bao ve

### Tong thoi gian: 5-9 tuan

---

## 10. Tai Lieu Tham Khao

### Papers

1. **LNS2**: "Anytime Multi-Agent Path Finding via Large Neighborhood Search"
   - Jiaoyang Li et al., AAAI 2022
   - https://arxiv.org/abs/2203.07846, https://arxiv.org/pdf/2203.07846

2. **LNS2+RL**: Phien ban ket hop RL voi LNS2
   - Cung nhom tac gia
   - RL dung de local replanning thay SIPP

3. **SIPP**: "SIPP: Safe Interval Path Planning for Dynamic Environments"
   - Phillips & Likhachev, ICRA 2011

4. **MAPF Survey**: "Multi-Agent Pathfinding: Definitions, Variants, and Benchmarks"
   - Stern et al., SoCS 2019

### Code References

- LNS2 goc:https://github.com/Jiaoyang-Li/MAPF-LNS2.git
- Benchmark maps: https://movingai.com/benchmarks/mapf/index.html

### Cac khai niem quan trong can hieu

| Khai niem | Giai thich |
|---|---|
| Makespan | So buoc cua agent cham nhat |
| Sum of Cost | Tong so buoc cua tat ca agents |
| Collision Pair | Cap agents xung dot (cung vi tri hoac swap) |
| Destroy Heuristic | Cach chon nhom agents de replan |
| ALNS | Adaptive Large Neighborhood Search - tu dong dieu chinh trong so |
| FOV | Field of View - vung quan sat cua RL agent (9x9) |
| Prioritized Planning | Xep hang agents va plan tuan tu |

---

## Tom Tat Khuyen Nghi

> **KHONG nen lam CUDA/song song cho LNS2** - qua kho, ROI thap, SIPP co dependency khong the song song don gian.
>
> **NEN tich hop RL da co vao viewer + benchmark** - code san co, data san co, ket qua ro rang, phu hop DATN.
>
> **Buoc dau tien: Kiem tra `./final/net_checkpoint.pkl` co ton tai khong.**

---

*Tao boi: AI Professor Guide*
*Cap nhat: 2026-03-07*
