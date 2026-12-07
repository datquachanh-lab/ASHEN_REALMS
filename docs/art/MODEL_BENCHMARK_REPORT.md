# ASHEN REALMS – BÁO CÁO BENCHMARK MODEL ĐỘNG (`MODEL_BENCHMARK_REPORT.md`)

**Ngày đo:** 2026-12-06  
**Dữ liệu thô:** `art/pipeline_tests/benchmark/benchmark_summary.csv` & `benchmark_assets_metrics.json`

---

## 1. Cấu hình môi trường đo

- **OS / CPU / RAM:** Windows 11 x64 | Total RAM `15.82 GB` (`FreeRAM` trước khi chạy `1.01–1.65 GB`) | Disk trống `113.97 GB`
- **JVM Sandbox:** OpenJDK `21.0.13.1` | `-Xms512M -Xmx1024M`
- **Server & Plugin:** Paper `1.21.4-232` | BetterModel `2.2.0` (`V1_21_R3`)

---

## 2. Kết quả đo thực tế

### A. Texture Benchmark (RGBA PNG, zlib level 9)
| Độ phân giải | Kích thước PNG (bytes) | Kích thước Base64 trong `.bbmodel` (bytes) |
|---|---|---|
| `16×16` | `1,005` | `1,340` |
| `32×32` | `3,644` | `4,860` |
| `64×64` | `14,222` | `18,964` |
| `128×128` | `56,525` | `75,368` |

### B. Geometry Benchmark (`.bbmodel` với texture `32×32`)
| Số Cuboids | Kích thước `.bbmodel` (bytes) |
|---|---|
| `8` | `9,282` |
| `16` | `13,179` |
| `32` | `20,975` |
| `64` | `36,647` |
| `128` | `68,052` |

### C. Server Load & Resource Pack (`build.zip`)
- **3 models (`22` cuboids):** BetterModel load time = `1,102 ms` | `build.zip` = `2,676,794 bytes` (`~2.55 MB`) | TPS 1m/5m = `20.0 / 20.0`
- **8 models (`270` cuboids):** BetterModel load time = `1,240 ms` (`+138 ms` cho `+248` cuboids) | `build.zip` = `2,703,939 bytes` (`+27,145 bytes`)
- **Concurrent Entity Spawn (`1, 5, 10, 25, 50, 100` models):** **NOT TESTED** — không dùng bot giả lập; cần đo với player/entity thật trong điều kiện RAM dư giả hơn (`FreeRAM` hiện tại ~`1.01 GB`) và theo dõi Client FPS thực tế.
