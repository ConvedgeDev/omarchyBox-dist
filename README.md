# omarchyBox downloads

## omarchyBox for Mac

**[1.0.1 release and SHA-256 for Apple Silicon](https://github.com/ConvedgeDev/omarchyBox-dist/releases/tag/mac-v1.0.1)** · [Stable channel](updates/macos/arm64/stable.json) · [Runtime sources](https://github.com/ConvedgeDev/omarchyBox-dist/releases/tag/runtime-source-v1.0.1)

Requires macOS 15 or later. Open the signed and notarized disk image and drag omarchyBox into Applications. Install manually once if you use 0.1.12 or earlier. Future updates are available from the lower-left corner of the launcher.

## Linux ARM64 desktop apps

Verified Linux ARM64 installer mirrors for **Claude Desktop** and **ChatGPT / Codex App**. Each Linux release contains the exact installer files published by Anthropic and OpenAI, plus a checksum file and machine-readable metadata for offline installs and reproducible downloads.

**English** · [中文说明](#中文说明)

## Download v0.1.33

| App | Version | Package format | Size | Release download |
| --- | --- | --- | --- | --- |
| Claude Desktop | 20.12914.0 | Debian ARM64 (`.deb`) | 182 MiB | [claude-desktop_20.12914.0_arm64.deb](https://github.com/ConvedgeDev/omarchyBox-dist/releases/download/v0.1.33/claude-desktop_20.12914.0_arm64.deb) |
| ChatGPT / Codex App | 26.1218.102019-1 | Arch Linux AArch64 (`.pkg.tar.zst`) | 542 MiB | [chatgpt-bin-26.1218.102019-1-aarch64.pkg.tar.zst](https://github.com/ConvedgeDev/omarchyBox-dist/releases/download/v0.1.33/chatgpt-bin-26.1218.102019-1-aarch64.pkg.tar.zst) |

Release files:

- [SHA256SUMS](https://github.com/ConvedgeDev/omarchyBox-dist/releases/download/v0.1.33/SHA256SUMS) — SHA-256 for both installer files.
- [desktop-arm64.json](https://github.com/ConvedgeDev/omarchyBox-dist/releases/download/v0.1.33/desktop-arm64.json) — versions, file sizes, vendor source URLs, signed-index URLs, signing-key fingerprints and verification methods.

The original vendor downloads remain available at the URLs recorded in `desktop-arm64.json`. The GitHub Release copies let you download and verify a known-good ARM64 build even when a vendor URL changes or a pinned version is removed from the live index.

Verified on 2027-01-01.

## Verify the downloads

Place the installer files and `SHA256SUMS` in the same directory, keeping the filenames shown above, then run:

```sh
# Linux
sha256sum --ignore-missing --check SHA256SUMS

# macOS
shasum --ignore-missing -a 256 --check SHA256SUMS
```

Each installer should report `OK`. You can verify either file by keeping only its line in `SHA256SUMS`.

The release checksums are generated from the downloaded package bytes after the vendor signatures and signed indexes have been checked:

- **Claude Desktop** — the publisher verifies Anthropic's official APT `Release` with `Release.gpg` and pins signing-key fingerprint `31DDDE24DDFAB679F42D7BD2BAA929FF1A7ECACE`. It checks the signed date and expiry, then verifies the size and SHA-256 of the ARM64 index and package. The tracked checkpoint rejects older signed metadata and changes to the signed document at the same date. See [Anthropic's Linux installation guide](https://support.claude.com/en/articles/10065433-install-claude-desktop).
- **ChatGPT / Codex App** — the package is recorded in OpenAI's OpenPGP-signed Arch repository index, and OpenAI also publishes a detached signature for the package. The publisher pins OpenAI's signing-key fingerprint `3BFA0E4AE8B8CC16A2D9BA684A3B4A566C4660E4`, verifies the repository index and package signature, and then verifies the signed size and SHA-256. See [OpenAI's Linux installation guide](https://learn.chatgpt.com/docs/linux/linux-app).

The publisher rejects version rollbacks and changes to an already published package at the same version for either vendor.

## Install on Linux

Download the package that matches your distribution and architecture, verify it with `SHA256SUMS`, then install it with the system package manager or the procedure described by the vendor.

- **Claude Desktop** — the Debian package targets the Ubuntu / Debian systems listed by Anthropic. Install the `.deb` with the distribution's package tooling and resolve any dependencies requested by the vendor package.
- **ChatGPT / Codex App** — the Arch Linux package targets Arch Linux AArch64. Install the `.pkg.tar.zst` with the distribution's package tooling and resolve any dependencies requested by the vendor package.

Only Linux ARM64 (`aarch64`) packages are mirrored here. For other distributions or architectures, use the vendor documentation and official download channels.

## Distribution

Vendor application packages, updates and support remain the responsibility of Anthropic and OpenAI. Use of each application is governed by its vendor terms: [Anthropic terms](https://www.anthropic.com/legal/consumer-terms) · [OpenAI terms](https://openai.com/policies/row-terms-of-use/).

## macOS launcher channel

The Mac client checks [stable.json](updates/macos/arm64/stable.json) on `main`. Each `mac-vX.Y.Z` GitHub release lists a direct download and its SHA-256. Only Cloudflare R2 stores the Mac DMG. The read-only [verification workflow](.github/workflows/verify-macos-update.yml) checks the manifest and downloads the exact file anonymously on every channel update. To verify locally, run `python3 -I scripts/verify_macos_update.py` in this checkout.

Linux bundles retain the `vX.Y.Z` tag format and GitHub **Latest**. The following publishing steps apply to Linux only.

## Maintainer publishing

Download the current official packages, refresh every generated file, tag the repository and publish the release assets with:

```sh
bash scripts/build-release.sh
```

Without `--release`, the script increments the Linux patch in `desktop-arm64.json`. Publishing requires that version to match the highest stable Linux tag on `origin`. Sync the checkout and tags if validation fails. To refresh the current Linux release, use `--replace-existing --release vX.Y.Z` with its exact tag. Add `--if-changed` to skip publishing when the verified vendor versions already match the current manifest. It requires `curl`, `gpg`, `python3`, `git` and an authenticated `gh` CLI; the GitHub workflow runs the same command on an Ubuntu runner.

The GitHub Actions workflow also runs daily at 09:17 Asia/Singapore. Scheduled runs verify the vendor indexes and publish the next patch only when a package version changes; unchanged runs exit without creating a release.

---

## 中文说明

### omarchyBox Mac 客户端

**[1.0.1 发布页与 SHA-256（Apple Silicon）](https://github.com/ConvedgeDev/omarchyBox-dist/releases/tag/mac-v1.0.1)** · [版本清单](updates/macos/arm64/stable.json) · [运行时源码](https://github.com/ConvedgeDev/omarchyBox-dist/releases/tag/runtime-source-v1.0.1)

需要 macOS 15 或更高版本。打开已签名并通过 Apple 公证的安装包，将 omarchyBox 拖入“应用程序”。0.1.12 及更早版本需手动升级一次，后续可在启动器左下角检查更新。

### Linux ARM64 桌面应用

这里镜像两个 Linux ARM64 桌面应用的官方安装包：**Claude Desktop** 和 **ChatGPT / Codex App**。每个 Linux Release 都包含 Anthropic 与 OpenAI 发布的原始安装文件，以及校验文件和机器可读清单元数据，方便离线安装、固定版本和重复下载。

## 下载 v0.1.33

| 应用 | 版本 | 安装包格式 | 大小 | Release 下载 |
| --- | --- | --- | --- | --- |
| Claude Desktop | 20.12914.0 | Debian ARM64（`.deb`） | 182 MiB | [claude-desktop_20.12914.0_arm64.deb](https://github.com/ConvedgeDev/omarchyBox-dist/releases/download/v0.1.33/claude-desktop_20.12914.0_arm64.deb) |
| ChatGPT / Codex App | 26.1218.102019-1 | Arch Linux AArch64（`.pkg.tar.zst`） | 542 MiB | [chatgpt-bin-26.1218.102019-1-aarch64.pkg.tar.zst](https://github.com/ConvedgeDev/omarchyBox-dist/releases/download/v0.1.33/chatgpt-bin-26.1218.102019-1-aarch64.pkg.tar.zst) |

Release 中的其他文件：

- [SHA256SUMS](https://github.com/ConvedgeDev/omarchyBox-dist/releases/download/v0.1.33/SHA256SUMS)：两个安装包的 SHA-256。
- [desktop-arm64.json](https://github.com/ConvedgeDev/omarchyBox-dist/releases/download/v0.1.33/desktop-arm64.json)：版本、字节数、厂商原始地址、签名索引地址、签名密钥指纹和验证方式。

`desktop-arm64.json` 里保留了厂商原始下载地址。GitHub Release 的副本用于在厂商链接变化或固定版本从实时索引移除后，仍能下载并核对已知可用的 ARM64 版本。

校验日期：2027-01-01。

## 校验下载

把安装包和 `SHA256SUMS` 放在同一目录，保留上表中的文件名，然后运行：

```sh
# Linux
sha256sum --ignore-missing --check SHA256SUMS

# macOS
shasum --ignore-missing -a 256 --check SHA256SUMS
```

安装包显示 `OK` 后再安装。只下载其中一个包时，也可以只保留 `SHA256SUMS` 中对应的那一行。

Release 里的校验值由已经通过厂商签名和签名索引验证的安装包字节生成：

- **Claude Desktop**：发布脚本使用 `Release.gpg` 验证 Anthropic 官方 APT `Release`，并固定校验公钥指纹 `31DDDE24DDFAB679F42D7BD2BAA929FF1A7ECACE`。脚本检查签名覆盖的日期和有效期，再校验 ARM64 索引和安装包的大小及 SHA-256。仓库记录最近通过验证的签名元数据，拒绝日期回退或同日期正文变更。[Anthropic Linux 安装说明](https://support.claude.com/en/articles/10065433-install-claude-desktop)
- **ChatGPT / Codex App**：安装包记录在 OpenAI 进行 OpenPGP 签名的 Arch 仓库索引中，OpenAI 还提供安装包的独立签名。发布脚本固定校验 OpenAI 签名密钥指纹 `3BFA0E4AE8B8CC16A2D9BA684A3B4A566C4660E4`，验证仓库索引签名、安装包签名，再核对签名索引中的大小和 SHA-256。[OpenAI Linux 安装说明](https://learn.chatgpt.com/docs/linux/linux-app)

两家厂商的安装包均与上次发布的清单比较。版本回退或同版本的安装包发生变更时，发布会停止。

## 在 Linux 安装

下载与发行版和架构匹配的安装包，用 `SHA256SUMS` 校验后，通过系统包管理工具或厂商说明中的方式安装。

- **Claude Desktop**：Debian 安装包面向 Anthropic 列出的 Ubuntu / Debian 系统。使用发行版的软件包工具安装 `.deb`，并处理厂商安装包要求的依赖。
- **ChatGPT / Codex App**：Arch Linux 安装包面向 Arch Linux AArch64。使用发行版的软件包工具安装 `.pkg.tar.zst`，并处理厂商安装包要求的依赖。

本仓库只镜像 Linux ARM64（`aarch64`）安装包。其他发行版或架构请使用厂商文档和官方下载渠道。

## 分发范围

第三方安装包、更新和支持由 Anthropic 与 OpenAI 提供，软件使用遵循各厂商条款：[Anthropic 条款](https://www.anthropic.com/legal/consumer-terms) · [OpenAI 条款](https://openai.com/policies/row-terms-of-use/)。

## macOS 启动器更新通道

客户端从 GitHub 的 [stable.json](updates/macos/arm64/stable.json) 读取版本和校验信息。每个 `mac-vX.Y.Z` 发布记录均提供 DMG 直链及 SHA-256。Mac 安装包只存储在 Cloudflare R2。清单变更时 GitHub Actions 自动匿名下载并复核。也可以在本仓库执行 `python3 -I scripts/verify_macos_update.py`。Linux 保留 `vX.Y.Z` 标签和 GitHub Latest。下面的发布命令仅用于 Linux。

## 维护者发布

运行下面的命令即可从官网下载当前安装包、刷新自动生成的文件、打 tag 并上传 GitHub Release：

```sh
bash scripts/build-release.sh
```

不传 `--release` 时，脚本会将 `desktop-arm64.json` 的 Linux 补丁版本加一。发布前会核对清单与 `origin` 上的最高稳定 Linux 标签是否一致。若验证失败，请先同步分支和标签。只允许用 `--replace-existing --release vX.Y.Z` 刷新与当前清单匹配的 Linux 版本。加上 `--if-changed` 后，如果官网版本与当前清单一致，脚本会直接结束，不再发布新 Release。脚本依赖 `curl`、`gpg`、`python3`、`git` 和已登录的 `gh`；仓库内的 GitHub Actions 工作流会在 Ubuntu runner 上执行同一脚本。

GitHub Actions 工作流还会每天新加坡时间 09:17 自动运行。定时任务会验证厂商签名索引，只在安装包版本变化时发布下一个补丁版本；版本未变化时不会创建重复 Release。
