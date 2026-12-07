# R5.1 Autonomous Real-Client Test Report (with R5.2 Pilot Integration)

- **Minecraft Client:** Java `1.21.4` (`AshenTester1`, `1280x720`, connected to `127.0.0.1:25575`)
- **Server:** Paper `1.21.4-232`, Java `21`, BetterModel `2.2.0`, `AshenR5SandboxHarness 1.0.1`
- **Packs:** R5.1 untouched (`8E24B95022B2AA87DA00C5818D563214F62E9AF508D5D336FDA4C045FD468AA9`), R5.2 Pilot (`893868897247D7660AAA5A22859242FE253C7ADF25C01F6CE723F54C58A4E986`)
- **Animation Commands:** `264/264 PASS` (`0` errors)
- **Performance (14 active models):** `20.00 TPS`, `0.66 ms` MSPT, `827/2048 MB` server heap
- **Environment Limitation:** `TFTClient-Win64-Shipping.exe` (Vanguard) blocked Win32 `SendInput` (`F3`/`F5` keystrokes) and `ffmpeg` was not installed for MP4 capture; client connection & deterministic camera were executed via `--quickPlayMultiplayer` + RCON + D3D11 `cua-driver` window capture.
