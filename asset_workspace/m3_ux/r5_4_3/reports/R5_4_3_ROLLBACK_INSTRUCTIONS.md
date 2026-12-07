# R5.4.3 Rollback Instructions

To revert the isolated BetterModel sandbox harness back to R5.4.2:
```powershell
Copy-Item -Force asset_workspace/m3_ux/r5_4_3/baseline/AshenR5SandboxHarness_r542_backup.jar .runtime_sandbox/m3_ux_r5_bettermodel/plugins/AshenR5SandboxHarness.jar
```
