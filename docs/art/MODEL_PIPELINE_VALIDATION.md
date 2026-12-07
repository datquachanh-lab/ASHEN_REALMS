# ASHEN REALMS – BÁO CÁO XÁC MINH PIPELINE MODEL (`MODEL_PIPELINE_VALIDATION.md`)

**Ngày kiểm thử:** 2026-12-06  
**Scene thử nghiệm:** `ASHEN_PIPELINE_TEST` (tạo tách biệt, không ảnh hưởng scene làm việc chính; file lưu tại `scratch/ashen_pipeline_test.blend`)  
**Mục tiêu:** Kiểm tra kỹ thuật dựng hình khối, rig, texture pixel art, animation và khả năng export trên Blender `5.3.0`.

---

## 1. Kết quả kiểm thử trên scene `ASHEN_PIPELINE_TEST`

Model thử nghiệm gồm **14 objects** (1 Armature `TestHumanoid_Rig` + 13 mesh khối: `Body`, `Head`, `Left_Arm`, `Right_Arm`, `Left_Leg`, `Right_Leg`, `Ear_L`, `Ear_R`, `Horn_L`, `Horn_R`, `Tail`, `Wing_L`, `Wing_R`). Các bộ phận bổ sung chỉ phục vụ kiểm tra kỹ thuật, không phải concept chủng tộc chính thức.

| Hạng mục kiểm tra | Trạng thái | Bằng chứng thực tế quan sát được |
|---|---|---|
| **Mesh & Hình học khối** | **PASS** | 13 mesh hộp (`8` verts, `6` faces, `12` tris mỗi mesh), `ngons=0`, `nonmanifold_edges=0`, `inside_out_islands=0`, `scale=[1.0, 1.0, 1.0]` |
| **Origin & Pivot** | **PASS** | Mỗi bộ phận đặt origin tại khớp giải phẫu (vai, hông, cổ, gốc cánh, gốc đuôi) |
| **Parent Hierarchy & Armature** | **PASS** | `TestHumanoid_Rig` dùng Blender 5.3 `armature.collections` (`Core` & `Attachments`), 14 bones phân cấp `root -> body -> head/arms/wings/tail`, vertex group gán trọng số `1.0` |
| **UV & Pixel Art Texture** | **PASS** | UV map quad chuẩn không có mặt diện tích 0 (`uv_zero_area_faces=0`), texture `PipelineTest_PixelTex` kích thước `16×16` |
| **Nearest-Neighbor Filtering** | **PASS** | `ShaderNodeTexImage.interpolation == 'Closest'` |
| **Z-fighting & Floating** | **PASS** | Chạy `qa_check.py`: `QA_PASS: True`, `ERRORS: []`, `ZFIGHTING: []`, `FLOATING: []` (sau khi chỉnh overlap khớp `0.05 px`) |
| **Animation cơ bản** | **PASS** | Keyframe khung hình `1 -> 12 -> 24` cho `arm_L/R`, `leg_L/R`, `wing_L/R`, `tail_01`; kiểm tra `action.layers` trả về `FCURVES_5X: 21`; kiểm tra trực quan strip 4 frame `[1, 6, 12, 18]` |
| **Front / Side / Back / Three-quarter View** | **PASS** | Chụp trực tiếp qua `look(mode="angles", views=["front","right","back","three_quarter"], shading="material")` và kiểm tra ảnh đầu ra |

---

## 2. Kiểm tra Export & Khả năng chuyển đổi định dạng

### Công cụ trên máy hiện tại
- **Blender 5.3.0:** Có sẵn (`C:\Program Files\WindowsApps\BlenderFoundation.Blender_5.3.0.0_x64__ppwjx1n5r4v9t\Blender\blender.exe`).
- **Blockbench:** **NOT FOUND** (chưa cài đặt trên máy).

### Kiểm tra khả năng Export trực tiếp từ Blender 5.3.0

Kiểm tra danh sách operator thực tế trong Blender 5.3.0 (`dir(bpy.ops.export_scene)` và `dir(bpy.ops.wm)`):

| Định dạng | Xuất trực tiếp từ Blender 5.3.0 | Trạng thái | Ghi chú & Ràng buộc thực tế |
|---|---|---|---|
| **Blender `.blend`** | Có (`wm.save_as_mainfile`) | **PASS** | Đã lưu `ashen_pipeline_test.blend` |
| **GLB / glTF (`.glb`)** | Có (`export_scene.gltf`) | **PASS** | Đã xuất `ashen_pipeline_test.glb` (`43,132 bytes`). **Không dùng trực tiếp được trong vanilla Minecraft Java** |
| **FBX (`.fbx`)** | Có (`export_scene.fbx`) | **PASS** | Đã xuất `ashen_pipeline_test.fbx` (`333,212 bytes`). **Không dùng trực tiếp được trong vanilla Minecraft Java** |
| **OBJ / USD / PLY / STL** | Có (`wm.obj_export`, `wm.usd_export`, ...) | **STATIC REVIEW PASS** | Chỉ dùng trao đổi hình học trung gian; OBJ không mang Armature/Animation |
| **Blockbench `.bbmodel`** | **Không có native exporter** | **BLOCKED** | Blender 5.3.0 không có operator xuất `.bbmodel`; chưa có Blockbench hoặc addon chuyển đổi được phê duyệt |
| **Minecraft Java `.json`** | **Không có native exporter** | **BLOCKED** | Yêu cầu xuất qua Blockbench hoặc exporter chuyên dụng (tuân thủ giới hạn cube `from/to` và góc xoay `±22.5°/±45°`) |
| **Bedrock `.geo.json`** | **Không có native exporter** | **BLOCKED** | Yêu cầu Blockbench hoặc công cụ chuyển đổi chuyên dụng cho Bedrock/ModelEngine/BetterModel |

---

## 3. Kết luận xác minh kỹ thuật

1. **Tạo hình khối + Rigging + Pixel Art `Closest` + Animation trên Blender 5.3.0:** Hoạt động ổn định (**PASS**).
2. **Nút thắt cổ chai duy nhất hiện tại là khâu Export sang định dạng Minecraft (`.bbmodel` / Java `.json` / `.geo.json`):** Hiện ở trạng thái **BLOCKED** do máy chưa cài Blockbench và chưa chọn plugin/hệ thống hiển thị model trên Paper 1.21.4.
