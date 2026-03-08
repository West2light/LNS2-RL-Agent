# Huong Dan Training Model Weights cho LNS2+RL

*Cap nhat: 2026-03-08*

---

## TIN QUAN TRONG: CO THE DOWNLOAD MODEL DA TRAIN

> **KHONG CAN TU TRAIN!** Tac gia da cung cap model weights tren Dropbox.

### Link Download (Model + Task Sets):

```
https://www.dropbox.com/scl/fo/bmn29rfzeb84ipgs81kqe/ADPMx_VNpDAdU_GEsNo9xnM?rlkey=i2d8gt4n1dfntt938s7asoq8a&st=bfz5revv&dl=0
```

Sau khi download, copy folder model vao `./final/` trong project:

```bash
# Sau khi download va giai nen:
cp -r <duong_dan_download>/final ./final/

# Kiem tra:
ls ./final/net_checkpoint.pkl
```

> Neu link Dropbox het han hoac khong truy cap duoc, phai tu train theo huong dan ben duoi.

---

## Cau Truc Repo Goc (3 Branches)

Repo goc: https://github.com/marmotlab/LNS2-RL

| Branch | Muc dich | Files chinh |
|---|---|---|
| `main` | **Training Stage 1** (curriculum learning) | `driver.py`, `runner.py`, `mapf_gym.py`, `model.py` |
| `second_stage` | **Training Stage 2** (fine-tune trong LNS2+RL) | `driver.py` (sua restore_path) |
| `LNS2_RL_eval` | **Evaluation** (code hien tai cua project) | `multi_eval.py`, `mapf_gym.py`, `mapf_env/` |

> **Project hien tai cua ban dang dung branch `LNS2_RL_eval`.** 
> Day la branch EVALUATION, KHONG co code training.

---

## Quy Trinh Training Day Du

### Tong Quan

```
Stage 1: Curriculum Learning (branch: main)
   |
   | Output: ./models/net_checkpoint.pkl (hoac ./final/)
   |
   v
Stage 2: Fine-tune trong LNS2+RL pipeline (branch: second_stage)
   |
   | Output: ./final/net_checkpoint.pkl  <-- DAY LA FILE CAN
   |
   v
Evaluation (branch: LNS2_RL_eval) <-- PROJECT HIEN TAI
   |
   | Input: ./final/net_checkpoint.pkl
   |
   v
Ket qua: Success Rate, Makespan, Sum of Cost
```

---

### Buoc 0: Cai Dat Moi Truong

```bash
# Tao conda environment (khuyen nghi Python 3.11)
conda create --name lns2rl python=3.11
conda activate lns2rl

# Cai dat dependencies
pip install -r requirements.txt

# Cai dat PyTorch voi CUDA 11.8
pip install torch==2.1.1+cu118 torchvision torchaudio \
    --extra-index-url https://download.pytorch.org/whl/cu118

# Cai dat Ray (distributed computing)
pip install -U "ray[default] @ https://s3-us-west-2.amazonaws.com/ray-wheels/latest/ray-3.0.0.dev0-cp311-cp311-manylinux2014_x86_64.whl"

# Cai dat C++ libraries
sudo apt update
sudo apt install libboost-all-dev libeigen3-dev
```

### Buoc 1: Clone Repo Goc

```bash
# Clone repo goc (co training code)
git clone https://github.com/marmotlab/LNS2-RL.git /tmp/LNS2-RL-original
cd /tmp/LNS2-RL-original

# Kiem tra cac branches
git branch -a
# main           <-- Training Stage 1
# second_stage   <-- Training Stage 2
# LNS2_RL_eval   <-- Evaluation (= project hien tai)
```

### Buoc 2: Build C++ Code

```bash
# Branch main chi co folder lns2/ can build
cd /tmp/LNS2-RL-original

git checkout main

# Build LNS2 C++
cd lns2
mkdir build && cd build
cmake ..
make
cd ../..
```

### Buoc 3: Training Stage 1 - Curriculum Learning

```bash
# Van o branch main
git checkout main

# Chay training (can GPU)
CUDA_VISIBLE_DEVICES=0 python driver.py
```

**Dieu gi xay ra trong Stage 1:**
- Model hoc tu cac task tu de den kho (curriculum learning)
- Tang dan ty le obstacles va so agents
- Su dung imitation learning tu ODrM* o dau moi do kho
- Agents duoc chon ngau nhien (khong dung ALNS)
- Model duoc luu vao `./models/` (hoac `./final/`)

**Thoi gian uoc tinh:** **Vai ngay** tren GPU manh (RTX 3060+)

**Tham so quan trong trong `alg_parameters.py`:**

| Tham so | Giai thich | Gia tri |
|---|---|---|
| FOV_SIZE | Kich thuoc vung nhin | 9 |
| NUM_CHANNEL | So kenh observation  | 31 |
| NET_SIZE | Kich thuoc hidden layer | 512 |
| N_ACTIONS | So actions | 5 |
| TIME_DEPT | So frames qua khu | 4 |

### Buoc 4: Training Stage 2 - Fine-tune

```bash
# Chuyen sang branch second_stage
cd /tmp/LNS2-RL-original
git checkout second_stage

# Build C++ (neu can)
cd lns2
mkdir build && cd build
cmake ..
make
cd ../..

# QUAN TRONG: Sua duong dan model tu Stage 1
# Mo file driver.py, tim dong 23, sua:
# restore_path = './final'    <-- Tro den model tu Stage 1

# Chay training Stage 2
CUDA_VISIBLE_DEVICES=0 python driver.py
```

**Dieu gi xay ra trong Stage 2:**
- Dung model tu Stage 1 lam diem xuat phat
- Setup giong het LNS2+RL khi chay that
- Dung ALNS de chon agents (giong LNS2)
- Cap nhat paths giong LNS2+RL algorithm
- Model cuoi cung duoc luu vao `./final/`

### Buoc 5: Copy Model Weights Ve Project

```bash
# Copy model da train ve project hien tai
cp -r /tmp/LNS2-RL-original/final/ /home/west2light/projects/LNS2-RL/final/

# Kiem tra
ls -la /home/west2light/projects/LNS2-RL/final/net_checkpoint.pkl
```

### Buoc 6: Chay Evaluation

```bash
cd /home/west2light/projects/LNS2-RL

# Chay evaluation voi model da train
CUDA_VISIBLE_DEVICES=0 python multi_eval.py
```

---

## Yeu Cau Phan Cung

### Toi Thieu De Chay Evaluation

| Thanh phan | Yeu cau |
|---|---|
| GPU | NVIDIA GPU voi CUDA 11.8+ (GTX 1060 6GB+) |
| RAM | 16 GB+ |
| Disk | 5 GB+ |
| OS | Ubuntu 20.04+ |

### Khuyen Nghi De Training

| Thanh phan | Khuyen nghi |
|---|---|
| GPU | RTX 3060 12GB tro len |
| RAM | 32 GB+ |
| Disk | 20 GB+ |
| Thoi gian | 3-7 ngay cho 2 stages |

---

## Cac Van De Thuong Gap

### 1. Loi "CUDA out of memory"

```bash
# Giam so threads trong multi_eval.py
NUM_thraed = 5     # Giam tu 10 xuong 5

# Hoac dung CPU (rat cham)
CUDA_VISIBLE_DEVICES= python multi_eval.py
```

### 2. Loi "LNS2 module not found"

```bash
# Can build lai C++ code
cd lns2
rm -rf build
mkdir build && cd build
cmake ..
make
```

### 3. Loi "mapf_env module not found"

```bash
# Chi co tren branch LNS2_RL_eval
cd mapf_env
rm -rf build
mkdir build && cd build
cmake ..
make
```

### 4. Loi "Ray init failed"

```bash
# Kiem tra phien ban Ray
pip show ray

# Neu bi loi, thu:
ray stop
CUDA_VISIBLE_DEVICES=0 python multi_eval.py
```

### 5. Khong tim thay driver.py

```
driver.py CHI CO TREN branch main va second_stage.
Branch LNS2_RL_eval (project hien tai) KHONG CO file nay.

=> Can clone repo goc va checkout dung branch.
```

---

## Phuong An Thay The (Neu Khong Train Duoc)

### Phuong an 1: Download tu Dropbox (KHUYEN NGHI)

Link: xem phan dau file nay.

### Phuong an 2: Lam do an chi voi LNS2 Pure

Neu khong co GPU hoac khong download duoc model:
- Benchmark LNS2 pure tren nhieu map/agents
- So sanh 3 destroy heuristics (Target vs Collision vs Random)
- Phan tich anh huong cua tham so (time_limit, local_agents)
- Trinh bay ly thuyet ve RL (doc paper) + giai thich tai sao RL cai thien

### Phuong an 3: Lien he tac gia

```
Email (tu paper):
- e0576114@u.nus.edu (Yutong Wang)
- guillaume.sartoretti@nus.edu.sg (Prof. Sartoretti)

Hoi: "Could you share the pretrained model weights?"
```

---

## Checklist

- [ ] Thu download model tu Dropbox truoc
- [ ] Neu khong duoc: clone repo goc, checkout branch main
- [ ] Cai dat moi truong (conda, PyTorch, Ray, Boost, Eigen)
- [ ] Build C++ code (lns2/)
- [ ] Chay driver.py (Stage 1)
- [ ] Checkout second_stage, chay driver.py (Stage 2)
- [ ] Copy ./final/ ve project
- [ ] Test bang multi_eval.py

---

## Files Quan Trong Trong Repo Goc (Branch main)

| File | Chuc nang |
|---|---|
| `driver.py` | **Entry point chinh** - khoi tao training, quan ly episodes |
| `runner.py` | Worker chay tren Ray - thu thap experience |
| `model.py` | Model wrapper - inference va training |
| `net.py` | Kien truc mang neural (ConvLSTM + ResNet + LSTM) |
| `mapf_gym.py` | RL Environment - MAPF + LNS2 |
| `alg_parameters.py` | Hyperparameters |
| `convlstm.py` | Convolutional LSTM |
| `world_property.py` | Map properties va heuristics |
| `dynamic_state.py` | Quan ly dynamic state cua agents |
| `util.py` | Utilities (seed, logging) |

> **Luu y:** `driver.py`, `runner.py`, `world_property.py`, `dynamic_state.py` 
> CHI CO tren branch `main` va `second_stage`, KHONG CO trong project hien tai.

---

*Tai lieu nay huong dan chi tiet cach lay model weights cho LNS2+RL.*
*Uu tien: Download tu Dropbox > Tu train > Lam do an khong RL.*
