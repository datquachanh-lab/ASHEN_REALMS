# PROJECT SETUP – ASHEN REALMS

Tài liệu này mô tả môi trường phát triển, cách kiểm tra công cụ và cấu trúc Maven cho plugin lõi **AshenRPG**.

## 1. Môi trường phát triển chuẩn

| Thành phần | Yêu cầu | Đường dẫn ghi nhận trên máy |
|---|---|---|
| Hệ điều hành | Windows 10/11 (x64) | Windows 11 |
| Java JDK | Eclipse Temurin JDK 21 | `C:\Program Files\Eclipse Adoptium\jdk-21.0.13.10002-hotspot` |
| Build Tool | Apache Maven 3.10.2 | `C:\Program Files\Apache\maven` |
| Minecraft Server | Paper 1.21.4 | Chưa tải vào `server/` |
| IDE | Google Antigravity | Đang sử dụng |
| Version Control | Git | Chưa cài đặt (cần cài bổ sung) |

### Lệnh kiểm tra môi trường

```powershell
java -version
javac -version
mvn -version
git --version
echo %JAVA_HOME%
```

### Lưu ý về `JAVA_HOME` và `PATH` trên Windows

- Nếu trong một phiên terminal cũ lệnh `java -version` vẫn trỏ về JRE 1.8 (`C:\Program Files (x86)\Common Files\Oracle\Java\javapath`) hoặc chưa nhận `javac`/`mvn` dù biến môi trường Machine (`JAVA_HOME`, `MAVEN_HOME`, `PATH`) đã được cấu hình:
  1. Đóng toàn bộ cửa sổ Google Antigravity / terminal đang mở và mở lại để tiến trình mới nạp lại biến môi trường từ Windows Registry.
  2. Hoặc kiểm tra lại thứ tự `PATH` hệ thống để `%JAVA_HOME%\bin` đứng **trước** `C:\Program Files (x86)\Common Files\Oracle\Java\javapath`.

### Hướng dẫn cài đặt Git (khi chưa có `git`)

Tải và cài đặt **Git for Windows** từ trang chính thức hoặc qua `winget`:

```powershell
winget install --id Git.Git -e --source winget
```

Sau khi cài xong, mở lại terminal / Google Antigravity và kiểm tra:

```powershell
git --version
```

## 2. Cấu hình Maven (`pom.xml`)

- **Coordinates**: `com.ashenrealms:AshenRPG:1.0.0-SNAPSHOT`
- **Encoding**: `UTF-8` cho cả mã nguồn (`project.build.sourceEncoding`) và báo cáo (`project.reporting.outputEncoding`).
- **Java Release**: `maven-compiler-plugin` `3.13.0` biên dịch với `<release>21</release>`.
- **Paper API (`1.21.4-R0.1-SNAPSHOT`)**:
  - Repository: `https://repo.papermc.io/repository/maven-public/`
  - Scope: `provided` — có mặt khi compile và test, **không** đóng gói vào `AshenRPG.jar`.
- **SQLite JDBC (`org.xerial:sqlite-jdbc:3.49.1.0`)**:
  - Scope: `compile` — được đóng gói vào `AshenRPG.jar` thông qua `maven-shade-plugin` `3.6.0`.
  - Loại trừ `org.slf4j:slf4j-api` để tránh xung đột với SLF4J do Paper 1.21.4 cung cấp sẵn.
  - Sử dụng `ServicesResourceTransformer` để bảo toàn `META-INF/services/java.sql.Driver`.
  - **Không** relocate package `org.sqlite` và **không** bật `minimizeJar` để đảm bảo native library JNI của SQLite JDBC hoạt động bình thường.
- **JUnit 5 (`org.junit.jupiter:junit-jupiter:5.11.4`)**:
  - Scope: `test`, chạy qua `maven-surefire-plugin` `3.5.2`.

## 3. Quy ước giai đoạn khởi tạo

- Không sửa đổi hoặc ghi đè `MASTER_BLUEPRINT.md`.
- Không tự ý sao chép file JAR đè vào `plugins/` khi chưa có xác nhận từ người dùng.
- File build đầu ra mặc định nằm tại `target/AshenRPG.jar`.
