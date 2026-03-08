# Tich Hop LNS2 vao Enhanced Map Viewer

## Trang Thai

**DA HOAN THANH** - File moi da duoc tao: `tools/lns2_viewer.py`

## Cach Su Dung

```bash
# Activate virtual environment
source lns2env/bin/activate

# Chay viewer voi map bat ky
python3 tools/lns2_viewer.py --map Map/den312d_map3.map
```

## Cac Maps Co San

| Map | Kich thuoc | Lenh chay |
|-----|-----------|-----------|
| `den312d_map3.map` | 65x81 | `python3 tools/lns2_viewer.py --map Map/den312d_map3.map` |
| `ht_chantry_map5.map` | 162x141 | `python3 tools/lns2_viewer.py --map Map/ht_chantry_map5.map` |
| `lak303d_map2.map` | 194x194 | `python3 tools/lns2_viewer.py --map Map/lak303d_map2.map` |
| `den520d_map4.map` | 256x257 | `python3 tools/lns2_viewer.py --map Map/den520d_map4.map` |
| `w_woundedcoast_map1.map` | 642x578 | `python3 tools/lns2_viewer.py --map Map/w_woundedcoast_map1.map` |

## Workflow Su Dung

1. Mo map voi lenh tren
2. Nhap so luong agents va min distance
3. Nhan "Generate Agents" de sinh agents ngau nhien
4. Nhan "Run LNS2" de chay thuat toan tim duong
5. Nhan "Play" de xem animation agents di chuyen

## Dieu Khien

| Thao tac | Chuc nang |
|----------|-----------|
| Scroll | Zoom in/out |
| Keo tha | Di chuyen ban do |
| R | Reset view |
| F | Fit to window |
| Space | Play/Pause animation |
| ESC | Thoat |

## Tinh Nang

- Cua so co dinh 1366x768 (phu hop man hinh HD)
- Panel thong tin ben phai (320px)
- Zoom/Pan muot ma
- Sinh agents tu dong
- Chay thuat toan LNS2
- Animation agents di chuyen
- Hien thi trang thai va tien trinh

## Cau Truc Code

```
lns2_viewer.py
    |-- Config              # Cau hinh chung
    |-- Button/InputBox     # UI components
    |-- InfoPanel           # Panel thong tin + controls
    |-- MapRenderer         # Hien thi map + agents
    |-- LNS2Viewer          # Main application
```

## Yeu Cau

- Python 3.x
- pygame
- LNS2 module (da build)

