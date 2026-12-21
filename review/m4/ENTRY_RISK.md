# Aetherion · Vào hai bãi đầu khi chưa đủ bộ T7

**Đề xuất** Giữ lựa chọn sang Aetherion khi đủ điều kiện nhiệm vụ và cấp. Với người chơi Vanguard đã có Greatsword T7 nhưng còn giáp T6, nên thử quái thường trước khi kéo tinh anh. Phép tính này không bảo đảm sống sót.

[448 tổ hợp theo bãi và loại quái](entry-risk.tsv) · [6.048 dòng từng chiêu](entry-hits.tsv) · [Tính theo JAR](../../tools/m4/EntryRisk.java) · [Kiểm tra độc lập](../../tools/m4/entry_risk.py)

## Human Vanguard cấp 45

| Giáp | HP tối đa | DEF | Chiêu trực tiếp mạnh nhất bãi 1 | Bãi 2 |
|---|---:|---:|---:|---:|
| Bốn món T6 | 1.803,36 | 197,42 | 4,17% HP | 4,02% HP |
| Bốn món T7 | 1.836,75 | 207,56 | 3,98% HP | 3,83% HP |

Tính mọi nhịp cùng trúng của một chiêu riêng lẻ. Hai tinh anh Astral Pegasus và Fallen Seraph đều chỉ xuất hiện ở cấp 48 tại đây. Quái thường cấp 46–48. Dùng kiếm T7 Common đánh mục tiêu chính, không chí mạng, cần 19–21 đòn với quái thường, 61 đòn với tinh anh ở cả hai bộ giáp. Từ đòn đầu tới đòn cuối theo hồi chiêu lý thuyết tương ứng 15,12–16,80 giây và 50,40 giây. Chưa tính chờ sau đòn cuối. [So sánh cả hành trình](CLASS_JOURNEY.md) tính cả nhịp chờ và có chí mạng.

## Phạm vi

Bảy tộc × 16 cách mặc × hai bãi × hai nhóm quái. Mã mask cộng 1 cho áo T7, 2 cho quần, 4 cho mũ, 8 cho giày. Món còn lại ở T6. Trong mẫu này, mỗi lần đổi riêng một món lên T7 giữ hoặc giảm tỷ lệ HP mất và số đòn cần thiết. Tỷ lệ HP lớn nhất trong cả bảy tộc giảm từ 4,31% còn 4,11% khi đổi đủ bốn món. Chỉ số tính bằng EquipmentManager.previewWithLoadout, StatManager và EquipmentStatProvider. Dùng HuntingAtlas.huntStats, Frontier.style, DamageCalculator, BasicAttackRules.cadence. Tách kiểm từng loài theo giao giữa dải cấp bãi và dải loài từ JAR.

Không tính trang sức, rune, cường hóa phụ, kỹ năng khác, khiên, buff, giảm chỉ số, hiệu ứng theo thời gian, nhiều mục tiêu, khống chế, miễn thương, vỡ Poise, hồi máu, độ trễ hoặc cửa sổ ra đòn. Chưa dùng Paper, người chơi hoặc bản đồ thật trong phép đo này. Không thay đổi cân bằng. JAR E0E779629071AFAECB4304335BE5913280A6617DE4DD05CDD1BAF283410A6188. RELEASE HOLD.
