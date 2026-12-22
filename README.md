<p align="center">
  <img src="docs/icon.png" width="96" alt="Cortex Terminal icon" />
</p>

<h1 align="center">Cortex Terminal</h1>

<p align="center">
  <b>Real Ubuntu on your Android phone. No root needed.</b>
</p>

<p align="center">
  <a href="https://github.com/ssfuisu/cortex/releases/latest"><img src="https://img.shields.io/github/v/release/ssfuisu/cortex?style=for-the-badge&color=89b4fa&labelColor=1e1e2e" alt="Latest release" /></a>
  <a href="https://github.com/ssfuisu/cortex/releases"><img src="https://img.shields.io/github/downloads/ssfuisu/cortex/total?style=for-the-badge&color=a6e3a1&labelColor=1e1e2e" alt="Downloads" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache%202.0-f9e2af?style=for-the-badge&labelColor=1e1e2e" alt="Apache 2.0" /></a>
</p>

<p align="center">
  <img src="docs/screenshots/cortex-neofetch.jpg" width="24%" alt="neofetch showing Ubuntu in Cortex" />
  <img src="docs/screenshots/cortex-keyboard.jpg" width="24%" alt="The terminal with tabs and extra keys" />
  <img src="docs/screenshots/cortex-api.jpg" width="24%" alt="cortex-api on the phone" />
  <img src="docs/screenshots/cortex-themes.jpg" width="24%" alt="Color themes" />
</p>

---

## Download the Shizuku-patched APK

[![Patch Cortex + Release APK](https://github.com/AlbatrozX/cortex/actions/workflows/patch-release.yml/badge.svg)](https://github.com/AlbatrozX/cortex/actions/workflows/patch-release.yml) [![Latest Shizuku fork release](https://img.shields.io/github/v/release/AlbatrozX/cortex?label=Shizuku%20fork%20release&color=89b4fa&labelColor=1e1e2e)](https://github.com/AlbatrozX/cortex/releases/latest)

**[Download the latest Shizuku-patched APK](https://github.com/AlbatrozX/cortex/releases/latest)** from this fork's Releases — signed with a stable key, so updates install over the previous version, with a SHA-256 checksum included.

## Fork: Shizuku-patched APK releases

This fork adds a minimal patch so Cortex is detected and can be authorized by
**Shizuku and its forks** (including Shizuku+), for shell bridges from the
Cortex terminal.

- `scripts/patch-cortex.py` patches the official APK manually. Only
  `AndroidManifest.xml` changes: the Shizuku/Shizuku+ `API_V23` permissions,
  `CortexService` exported for background relaunch, and `versionCode +1`.
- `.github/workflows/patch-release.yml` checks every day (and can be run
  manually): when a new official Cortex release appears, it downloads the
  official APK, patches and signs it, then publishes it automatically in this
  fork's [Releases](https://github.com/AlbatrozX/cortex/releases) with its
  SHA-256 checksum.
- For update-over-install with data preserved, signing must stay stable:
  add the `KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS` and
  `KEY_PASSWORD` GitHub Actions secrets once. Without them, the workflow uses
  an ephemeral key and warns in the release notes that the APK cannot be
  installed over the previous patched build.

Prepared with AI assistance and tested by me.

The rest of this README is the upstream Cortex documentation.

---

## What is Cortex?

Cortex is a terminal app for Android. It puts **Ubuntu 26.04** on your phone, so you can use the
same commands and programs as on a Linux computer.

- You install programs with `apt`, just like on Ubuntu.
- Programs run at the full speed of your phone.
- You do **not** need root. You do **not** need a computer.

## How is it different from other Linux apps?

Most apps that put Linux on a phone use a tool called **PRoot**. PRoot stands between every
program and Android and checks each thing the program does. That works, but it makes programs
slow.

**Cortex does not use PRoot.** It also does not use a virtual machine or an emulator. Ubuntu's
programs run directly on your phone's processor, like Android's own apps. A small library inside
Cortex only fixes the few things that are different on Android, such as where files are kept.
That is why programs start fast and run at almost the full speed of your phone.

So Cortex is not a plain Ubuntu terminal: it is real Ubuntu 26.04, made to run on Android
**without root, without PRoot and without a virtual machine**.

## Install

1. Download **`Cortex-<version>-Shizuku.apk`** from the
   [latest release of this fork](https://github.com/AlbatrozX/cortex/releases/latest).
   (This fork publishes the Shizuku-patched build. For the unpatched upstream build instead, see [ssfuisu/cortex](https://github.com/ssfuisu/cortex/releases/latest).)
2. Open the file on your phone and allow the install.
3. Open Cortex. The first start takes a minute while Ubuntu is set up.

You need **Android 7.0 or newer**.

## First steps

Type a command and press Enter. Some to try:

```bash
sudo apt update                 # get the list of programs
sudo apt install python3 git    # install programs
python3                         # start Python
cd /sdcard/Download             # your phone's Download folder
```

Want a desktop with windows and a web browser? Open the menu and tap **Desktop**.

## What can I do with it?

- Write code: Python, Node.js, C, C++, Rust, Go, Java
- Use `git` and work on your projects
- Run small servers and bots (nginx, Redis, a Telegram bot)
- Connect from your computer with SSH (`cortex-sshd`)
- Use your phone from scripts: notifications, clipboard, battery, vibration (`cortex-api`)

## Good to know

- **Is it safe?** Yes. Cortex is a normal app. It cannot change Android or other apps.
  Uninstalling it removes everything it installed.
- **Your phone's files** are in `/sdcard`, after you allow storage access.
  Be careful: commands can delete files there.
- **What does not work:** Docker, `systemd`, and anything that needs real root access to the
  phone's system.
- **`pip install` refuses?** That is Ubuntu's rule. Use `sudo apt install python3-NAME`
  or `python3 -m venv`.

## Help

- Found a problem? Go to **Settings > Send a bug report** in the app, then open an
  [issue](https://github.com/ssfuisu/cortex/issues) and attach the file.
- Questions: [Telegram](https://t.me/ratzgn)
- How it works inside, in detail: [technical README](docs/TECHNICAL.md)
- What changed in each version: [CHANGELOG](CHANGELOG.md)

---

<p align="center">
  Apache License 2.0
</p>
