# nyx-rules-auto

全自动每日更新的 Nyx 服务端分流规则库（基于 GitHub Actions + `MetaCubeX/meta-rules-dat`）。

## 3 步启用

1. 在 GitHub 新建一个 **Public（公开）** 仓库（例如 `nyx-rules`），把本压缩包里的全部文件上传/推送到 `main` 分支。
2. 打开仓库的 **Actions** 页面，点击左侧 `Auto Update Nyx Split-Routing Rules` → 点 **Run workflow** 手动触发一次，之后每天北京时间 04:00 自动更新 `exit-unlock.txt`。
3. 在 RackNerd VPS 上升级到 `nyx-server v2.3.2-r70` 后，执行下面这一行把规则源指向你的 GitHub 仓库（把 `<你的用户名>` 替换掉）：
   ```bash
   echo 'RULES_URL="https://raw.githubusercontent.com/<你的用户名>/nyx-rules/main/exit-unlock.txt"' >> /etc/nyx/ota.env
   ```
   然后进 `nyx` → `3` → `3` 同步一次即可（此后 `nyx-server` 每 24 小时自动静默拉取最新版）。
