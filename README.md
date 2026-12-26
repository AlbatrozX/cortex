# Français

🇫🇷 FR — Page vitrine : https://albatrozx.github.io/cortex-with-shizuku/

Préparé avec l'aide d'une IA et testé par moi-même.

![Cortex with Shizuku](preview-fr.png)

<p align="center">
  <img src="docs/icon.png" width="96" alt="Icône de Cortex Terminal" />
</p>

<h1 align="center">Cortex Terminal</h1>

<p align="center">
  <b>Ubuntu réel sur votre téléphone Android. Sans root.</b>
</p>

<p align="center">
  <a href="https://github.com/ssfuisu/cortex/releases/latest"><img src="https://img.shields.io/github/v/release/ssfuisu/cortex?style=for-the-badge&color=89b4fa&labelColor=1e1e2e&label=Derni%C3%A8re%20version" alt="Dernière version" /></a>
  <a href="https://github.com/ssfuisu/cortex/releases"><img src="https://img.shields.io/github/downloads/ssfuisu/cortex/total?style=for-the-badge&color=a6da95&labelColor=1e1e2e&label=T%C3%A9l%C3%A9chargements" alt="Téléchargements" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-Apache%202.0-f9e2af?style=for-the-badge&labelColor=1e1e2e" alt="Licence Apache 2.0" /></a>
</p>

<p align="center">
  <img src="docs/screenshots/cortex-neofetch.jpg" width="24%" alt="neofetch montrant Ubuntu dans Cortex" />
  <img src="docs/screenshots/cortex-keyboard.jpg" width="24%" alt="Le terminal avec ses onglets et ses touches supplémentaires" />
  <img src="docs/screenshots/cortex-api.jpg" width="24%" alt="cortex-api sur le téléphone" />
  <img src="docs/screenshots/cortex-themes.jpg" width="24%" alt="Thèmes de couleurs" />
</p>

## Télécharger l’APK corrigé pour Shizuku

> **Vous cherchez Cortex Terminal détecté par Shizuku ?** Téléchargez l’APK corrigé depuis les Releases de ce dépôt : il est signé avec une clé stable et la somme SHA-256 est incluse.

**[Téléchargez le dernier APK corrigé pour Shizuku](https://github.com/AlbatrozX/cortex-with-shizuku/releases/latest)** depuis les Releases de ce fork — signé avec une clé stable, donc les mises à jour s’installent par-dessus la version précédente, avec une somme de contrôle SHA-256 incluse.

[![Corriger Cortex et publier l’APK](https://github.com/AlbatrozX/cortex-with-shizuku/actions/workflows/patch-release.yml/badge.svg)](https://github.com/AlbatrozX/cortex-with-shizuku/actions/workflows/patch-release.yml) [![Dernière version Shizuku du fork](https://img.shields.io/github/v/release/AlbatrozX/cortex-with-shizuku?label=Version%20Shizuku%20du%20fork&color=89b4fa&labelColor=1e1e2e)](https://github.com/AlbatrozX/cortex-with-shizuku/releases/latest)

## Fork : versions corrigées pour Shizuku

Ce fork ajoute un correctif minimal pour que Cortex soit détecté et puisse être autorisé par **Shizuku et ses forks** (dont Shizuku+), pour les ponts shell depuis le terminal Cortex.

- `scripts/patch-cortex.py` corrige manuellement l’APK officiel. Seuls `AndroidManifest.xml` et l’adresse de mise à jour intégrée changent : les permissions `API_V23` de Shizuku et Shizuku+, `CortexService` exporté pour le redémarrage en arrière-plan, `versionCode +1`, et le bouton de mise à jour qui récupère toujours la version Shizuku de ce fork via `update.json`.
- `.github/workflows/patch-release.yml` vérifie chaque jour (et peut être lancé manuellement) : quand une nouvelle version officielle de Cortex paraît, il télécharge l’APK officiel, le corrige et le signe, puis le publie automatiquement dans les [Releases de ce fork](https://github.com/AlbatrozX/cortex-with-shizuku/releases), avec sa somme de contrôle SHA-256.
- Pour que l’installation par-dessus conserve les données, la signature doit rester stable : ajoutez une fois les secrets GitHub Actions `KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS` et `KEY_PASSWORD`. Sans eux, le workflow utilise une clé éphémère et avertit dans les notes de version que l’APK ne peut pas être installé par-dessus la version corrigée précédente.

Préparé avec l’aide d’une IA et testé par moi.

La suite de cette section est la documentation du projet d’origine, traduite en français.

## Qu’est-ce que Cortex ?

Cortex est une application de terminal pour Android. Elle met **Ubuntu 26.04** sur votre téléphone, pour utiliser les mêmes commandes et les mêmes programmes que sur un ordinateur Linux.

- Vous installez des programmes avec `apt`, comme sur Ubuntu.
- Les programmes tournent à la pleine vitesse de votre téléphone.
- Il ne faut **pas** de root. Il ne faut **pas** d’ordinateur.

## En quoi est-il différent des autres applications Linux ?

La plupart des applications qui mettent Linux sur un téléphone utilisent un outil appelé **PRoot**. PRoot se place entre chaque programme et Android et contrôle tout ce que fait le programme. Cela fonctionne, mais ralentit les programmes.

**Cortex n’utilise pas PRoot.** Il n’utilise pas non plus de machine virtuelle ni d’émulateur. Les programmes d’Ubuntu tournent directement sur le processeur de votre téléphone, comme les applications d’Android. Une petite bibliothèque dans Cortex gère les quelques différences d’Android, par exemple l’endroit où sont gardés les fichiers. C’est pour cela que les programmes démarrent vite et tournent presque à la pleine vitesse de votre téléphone.

Cortex n’est donc pas un simple terminal Ubuntu : c’est Ubuntu 26.04 réel, adapté pour tourner sur Android **sans root, sans PRoot et sans machine virtuelle**.

## Installation

1. Téléchargez **Cortex-&lt;version&gt;-arm64-v8a-Shizuku.apk** depuis la [dernière version de ce fork](https://github.com/AlbatrozX/cortex-with-shizuku/releases/latest). (Ce fork publie la version corrigée pour Shizuku ; pour la version d’origine non corrigée, voir [ssfuisu/cortex](https://github.com/ssfuisu/cortex/releases/latest).)
2. Ouvrez le fichier sur votre téléphone et autorisez l’installation.
3. Ouvrez Cortex. Le premier démarrage prend environ une minute, le temps qu’Ubuntu soit configuré.

Il vous faut **Android 7.0 ou plus récent**.

## Premiers pas

Tapez une commande et appuyez sur Entrée. Essayez par exemple :

```bash
sudo apt update            # obtenir la liste des programmes
sudo apt install python3 git   # installer des programmes
python3                    # démarrer Python
cd /sdcard/Download        # le dossier Téléchargements de votre téléphone
```

Vous voulez un bureau avec fenêtres et un navigateur web ? Ouvrez le menu et touchez **Desktop**.

## Que puis-je en faire ?

- Écrire du code : Python, Node.js, C, C++, Rust, Go, Java…
- Utiliser `git` et travailler sur vos projets
- Faire tourner de petits serveurs et des robots (nginx, Redis, un robot Telegram)
- Vous connecter depuis votre ordinateur en SSH (`cortex-api`)
- Utiliser votre téléphone depuis des scripts : notifications, presse-papiers, batterie, vibration (`cortex-api`)

## Bon à savoir

- **Est-ce sûr ?** Oui. Cortex est une application normale. Elle ne peut modifier ni Android ni les autres applications. La désinstallation supprime tout ce qu’elle a installé.
- **Vos fichiers** sont dans `/sdcard`, une fois l’accès au stockage autorisé. Attention : des commandes peuvent supprimer des fichiers là-bas.
- **Ce qui ne fonctionne pas :** Docker, `systemd` et tout ce qui exige un accès root réel au téléphone.
- **`pip install` refuse ?** C’est la règle d’Ubuntu. Utilisez `sudo apt install python3-NAME` ou `python3 -m venv`.

## Aide

- Un problème ? Allez dans **Settings > Send a bug report** dans l’application, puis ouvrez un [ticket](https://github.com/ssfuisu/cortex/issues) et joignez le fichier.
- Des questions : [Telegram](https://t.me/ratzgn)
- Comment ça fonctionne à l’intérieur, en détail : [README technique](docs/TECHNICAL.md) (en anglais)
- Ce qui a changé dans chaque version : [CHANGELOG](CHANGELOG.md) (en anglais) · [Contribuer](CONTRIBUTING.md)

---

Licence Apache 2.0

---

# English

![Cortex with Shizuku](preview-en.png)

🌐 EN — Project page: https://albatrozx.github.io/cortex-with-shizuku/

<p align="center">
  <img src="docs/icon.png" width="96" alt="Cortex Terminal icon" />
</p>

<h1 align="center">Cortex Terminal</h1>

<p align="center">
  <b>Real Ubuntu on your Android phone. No root needed.</b>
</p>

<p align="center">
  <a href="https://github.com/ssfuisu/cortex/releases/latest"><img src="https://img.shields.io/github/v/release/ssfuisu/cortex?style=for-the-badge&color=89b4fa&labelColor=1e1e2e" alt="Latest release" /></a>
  <a href="https://github.com/ssfuisu/cortex/releases"><img src="https://img.shields.io/github/downloads/ssfuisu/cortex/total?style=for-the-badge&color=a6da95&labelColor=1e1e2e" alt="Downloads" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache%202.0-f9e2af?style=for-the-badge&labelColor=1e1e2e" alt="Apache 2.0" /></a>
</p>

<p align="center">
  <img src="docs/screenshots/cortex-neofetch.jpg" width="24%" alt="neofetch showing Ubuntu in Cortex" />
  <img src="docs/screenshots/cortex-keyboard.jpg" width="24%" alt="The terminal with tabs and extra keys" />
  <img src="docs/screenshots/cortex-api.jpg" width="24%" alt="cortex-api on the phone" />
  <img src="docs/screenshots/cortex-themes.jpg" width="24%" alt="Color themes" />
</p>

## Download the Shizuku-patched APK

> **Looking for Cortex Terminal detected by Shizuku?** Download the patched APK from this repository’s Releases: it is signed with a stable key and the SHA-256 checksum is included.

**[Download the latest Shizuku-patched APK](https://github.com/AlbatrozX/cortex-with-shizuku/releases/latest)** from this fork’s Releases — signed with a stable key, so updates install over the previous version, with a SHA-256 checksum included.

[![Patch Cortex + Release APK](https://github.com/AlbatrozX/cortex-with-shizuku/actions/workflows/patch-release.yml/badge.svg)](https://github.com/AlbatrozX/cortex-with-shizuku/actions/workflows/patch-release.yml) [![Latest Shizuku fork release](https://img.shields.io/github/v/release/AlbatrozX/cortex-with-shizuku?label=Shizuku%20fork%20release&color=89b4fa&labelColor=1e1e2e)](https://github.com/AlbatrozX/cortex-with-shizuku/releases/latest)

## Fork: Shizuku-patched releases

This fork adds a minimal patch so Cortex is detected and can be authorized by **Shizuku and its forks** (including Shizuku+), for shell bridges from the Cortex terminal.

- `scripts/patch-cortex.py` patches the official APK manually. Only `AndroidManifest.xml` and the built-in update address change: the Shizuku/Shizuku+ `API_V23` permissions, `CortexService` exported for background relaunch, `versionCode +1`, and an update button that always downloads this fork’s Shizuku build through `update.json`.
- `.github/workflows/patch-release.yml` checks every day (and can be run manually): when a new upstream Cortex release appears, it downloads the official APK, patches and signs it, then publishes it automatically in this fork’s [Releases](https://github.com/AlbatrozX/cortex-with-shizuku/releases), with its SHA-256 checksum.
- For update-over-install with data preserved, signing must stay stable: add the `KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS` and `KEY_PASSWORD` GitHub Actions secrets once. Without them, the workflow uses an ephemeral key and warns in the release notes that the APK cannot be installed over the previous patched build.

Prepared with the help of an AI and tested by myself.

The rest of this section is the upstream Cortex documentation.

## What is Cortex?

Cortex is a terminal app for Android. It puts **Ubuntu 26.04** on your phone, so you can use the same commands and programs as on a Linux computer.

- You install programs with `apt`, just like on Ubuntu.
- Programs run at the full speed of your phone.
- You do **not** need root. You do **not** need a computer.

## How is it different from other Linux apps?

Most apps that put Linux on a phone use a tool called **PRoot**. PRoot stands between every program and Android and checks each thing the program does. That works, but it makes programs slow.

**Cortex does not use PRoot.** It also does not use a virtual machine or an emulator. Ubuntu’s programs run directly on your phone’s processor, like Android’s own apps. A small library inside Cortex handles the few things that are different on Android, such as where files are kept. That is why programs start fast and run at almost the full speed of your phone.

So Cortex is not a plain Ubuntu terminal: it is real Ubuntu 26.04, made to run on Android **without root, without PRoot and without a virtual machine**.

## Install

1. Download **Cortex-&lt;version&gt;-arm64-v8a-Shizuku.apk** from this fork’s [latest release](https://github.com/AlbatrozX/cortex-with-shizuku/releases/latest). (This fork publishes the Shizuku-patched build; for the unpatched upstream build, see [ssfuisu/cortex](https://github.com/ssfuisu/cortex/releases/latest).)
2. Open the file on your phone and allow the installation.
3. Open Cortex. The first start takes about a minute while Ubuntu is set up.

You need **Android 7.0 or newer**.

## First steps

Type a command and press Enter. Try, for example:

```bash
sudo apt update            # get the list of programs
sudo apt install python3 git   # install programs
python3                    # start Python
cd /sdcard/Download        # your phone’s Download folder
```

Want a desktop with windows and a web browser? Open the menu and tap **Desktop**.

## What can I do with it?

- Write code: Python, Node.js, C, C++, Rust, Go, Java, …
- Use `git` and work on your projects
- Run small servers and bots (nginx, Redis, a Telegram bot)
- Connect from your computer with SSH (`cortex-api`)
- Use your phone from scripts: notifications, clipboard, battery, vibration (`cortex-api`)

## Good to know

- **Is it safe?** Yes. Cortex is a normal app. It cannot change Android or other apps. Uninstalling removes everything it installed.
- **Your files** are in `/sdcard`, after you allow storage access. Be careful: commands can delete files there.
- **What does not work:** Docker, `systemd`, and anything that needs real root access to the phone.
- **`pip install` refuses?** That is Ubuntu’s rule. Use `sudo apt install python3-NAME` or `python3 -m venv`.

## Help

- A problem? Go to **Settings > Send a bug report** in the app, then open an [issue](https://github.com/ssfuisu/cortex/issues) and attach the file.
- Questions: [Telegram](https://t.me/ratzgn)
- How it works inside, in detail: [Technical README](docs/TECHNICAL.md)
- What changed in each version: [CHANGELOG](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

---

Apache License 2.0
