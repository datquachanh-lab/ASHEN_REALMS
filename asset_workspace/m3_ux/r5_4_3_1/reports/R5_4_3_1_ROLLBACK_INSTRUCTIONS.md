# Restore the isolated R5.4.3 harness

Use the sandbox at `.runtime_sandbox/m3_ux_r5_bettermodel`. End the owned test session with the Paper console `stop` command and wait for its recorded process to exit. Check that port 25575 is free. The original preflight record in `baseline/runtime_preflight.json` identifies the configuration backup and hashes.

From the repository root in PowerShell, with the sandbox offline, run the following.

```powershell
$backup = 'asset_workspace/m3_ux/r5_4_3_1/baseline/AshenR5SandboxHarness_r543_backup.jar'
$target = '.runtime_sandbox/m3_ux_r5_bettermodel/plugins/AshenR5SandboxHarness.jar'
$expected = 'ADDE51051C3009B5A1469B73B5596A7B3FE7AD031671A976ACA259AFFE363F9A'
if ((Get-FileHash $backup).Hash -ne $expected) { throw 'Backup hash mismatch' }
if (Get-NetTCPConnection -LocalPort 25575 -State Listen -ErrorAction SilentlyContinue) { throw 'Sandbox port in use' }
Copy-Item -LiteralPath $backup -Destination $target
if ((Get-FileHash $target).Hash -ne $expected) { throw 'Restored JAR hash mismatch' }
```

Configuration backup files reside under `.backups/r5431_preflight`. Compare the current files with their hashes in the preflight record before restoring individual changed files. The Minecraft world and player test state are distinct from the harness rollback. Configuration files containing local access settings stay in the private backup. If a pending-owned-entity record exists, recover its exact UUID in the sandbox before reverting to a harness version that cannot process it.
