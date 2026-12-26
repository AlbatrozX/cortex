#!/usr/bin/env python3
"""Français

Patch minimal de l’APK officiel Cortex pour Shizuku et ses forks.

Principe (celui prouvé sur le téléphone le 21/12/2026) :
  1. apktool décode l’APK officiel ;
  2. on modifie UNIQUEMENT AndroidManifest.xml :
       - permissions moe.shizuku.manager.permission.API_V23
         et af.shizuku.plus.permission.API_V23 (détection par Shizuku
         et ses forks, pour les passerelles shell) ;
       - CortexService exported=true (relance du service en arrière-plan
         sans ouvrir l’interface) ;
       - versionCode +1 / versionName +0.0.1 (mise à jour par-dessus) ;
  3. apktool reconstruit, mais on ne garde de la reconstruction QUE le
     AndroidManifest.xml binaire, réinjecté dans l’APK officiel d’origine :
     toutes les autres entrées restent identiques à l’officiel ;
  4. zipalign + signature (keystore fourni par l’environnement, jamais
     dans le dépôt) + double vérification (aapt + apksigner verify).

Usage :
  KEYSTORE=... KEYSTORE_PASSWORD=... KEY_ALIAS=... KEY_PASSWORD=... \
    python3 scripts/patch-cortex.py Cortex-officiel.apk Cortex-Shizuku.apk

Outils requis : java + apktool.jar (APKTOOL_JAR ou ./apktool.jar),
zipalign, apksigner, aapt (Android SDK build-tools, dans le PATH).

English

Minimal patch of the official Cortex APK for Shizuku and its forks.

Principle (the one proven on the phone on 2026-12-21):
  1. apktool decodes the official APK;
  2. ONLY AndroidManifest.xml is modified:
       - permissions moe.shizuku.manager.permission.API_V23
         and af.shizuku.plus.permission.API_V23 (detection by Shizuku
         and its forks, for shell bridges);
       - CortexService exported=true (background service relaunch
         without opening the interface);
       - versionCode +1 / versionName +0.0.1 (update over the previous version);
  3. apktool rebuilds, but only the binary AndroidManifest.xml is kept
     from the rebuild and reinjected into the original official APK:
     every other entry stays identical to the official one;
  4. zipalign + signing (keystore provided by the environment, never
     in the repository) + double verification (aapt + apksigner verify).

Usage:
  KEYSTORE=... KEYSTORE_PASSWORD=... KEY_ALIAS=... KEY_PASSWORD=... \
    python3 scripts/patch-cortex.py Cortex-official.apk Cortex-Shizuku.apk

Required tools: java + apktool.jar (APKTOOL_JAR or ./apktool.jar),
zipalign, apksigner, aapt (Android SDK build-tools, in the PATH).
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

PERMISSIONS = [
    "moe.shizuku.manager.permission.API_V23",
    "af.shizuku.plus.permission.API_V23",
]
SERVICE_SUFFIX = "CortexService"


def run(cmd, **kw):
    subprocess.run(cmd, check=True, **kw)


def bump_version(name):
    # 1.30.11 -> 1.30.12 (dernier nombre +1) / 1.30.11 -> 1.30.12 (last number +1)
    parts = name.split(".")
    parts[-1] = str(int(parts[-1]) + 1)
    return ".".join(parts)


def patch_manifest(xml):
    for perm in PERMISSIONS:
        if perm in xml:
            continue  # déjà présente / already present
        tag = f'    <uses-permission android:name="{perm}"/>\n'
        xml, n = re.subn(r"(<manifest\b[^>]*>)", r"\1\n" + tag, xml, count=1)
        if n == 0:
            raise SystemExit(f"balise <manifest> introuvable / <manifest> tag not found ({perm})")
    m = re.search(r"<service\b[^>]*android:name=\"[^\"]*" + re.escape(SERVICE_SUFFIX) + r"\"[^>]*>", xml)
    if not m:
        raise SystemExit(f"service *{SERVICE_SUFFIX} introuvable dans le manifeste / service *{SERVICE_SUFFIX} not found in the manifest")
    tag = m.group(0)
    if 'android:exported="true"' not in tag:
        if "android:exported=" in tag:
            new = re.sub(r'android:exported="[^"]*"', 'android:exported="true"', tag)
        else:
            new = tag.replace("<service ", '<service android:exported="true" ', 1)
        xml = xml[: m.start()] + new + xml[m.end() :]
    return xml


def patch_yml(yml):
    code = re.search(r"versionCode:\s*'?(\d+)'?", yml)
    name = re.search(r"versionName:\s*'?([^'\n]+)'?", yml)
    if not code or not name:
        raise SystemExit("versionCode/versionName introuvables dans apktool.yml / versionCode/versionName not found in apktool.yml")
    new_code = str(int(code.group(1)) + 1)
    new_name = bump_version(name.group(1).strip())
    yml = re.sub(r"(versionCode:\s*)'?\d+'?", r"\g<1>'" + new_code + "'", yml, count=1)
    yml = re.sub(r"(versionName:\s*)'?[^'\n]+'?", r"\g<1>'" + new_name + "'", yml, count=1)
    return yml, new_name


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage : patch-cortex.py <APK officiel> <APK patché> / Usage: patch-cortex.py <official APK> <patched APK>")
    src, dst = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    keystore = os.environ.get("KEYSTORE")
    if not keystore or not os.path.isfile(keystore):
        raise SystemExit("KEYSTORE (fichier .keystore) requis, hors dépôt / KEYSTORE (.keystore file) required, outside the repository")
    apktool = os.environ.get("APKTOOL_JAR", "apktool.jar")
    for tool in ("java", "zipalign", "apksigner", "aapt"):
        if not shutil.which(tool):
            raise SystemExit(f"outil manquant dans le PATH : {tool} / tool missing from the PATH: {tool}")
    if not os.path.isfile(apktool):
        raise SystemExit(f"apktool.jar introuvable : {apktool} (APKTOOL_JAR) / apktool.jar not found: {apktool} (APKTOOL_JAR)")

    with tempfile.TemporaryDirectory() as tmp:
        decoded = os.path.join(tmp, "decoded")
        decode_cmd = ["java", "-jar", apktool, "d", "-f", "-s"]
        if os.environ.get("APKTOOL_FRAMEWORK"):
            decode_cmd += ["--frame-path", os.environ["APKTOOL_FRAMEWORK"]]
        run(decode_cmd + ["-o", decoded, src], stdout=subprocess.DEVNULL)

        manifest_path = os.path.join(decoded, "AndroidManifest.xml")
        xml = open(manifest_path, encoding="utf-8").read()
        open(manifest_path, "w", encoding="utf-8").write(patch_manifest(xml))

        yml_path = os.path.join(decoded, "apktool.yml")
        yml = open(yml_path, encoding="utf-8").read()
        yml, new_name = patch_yml(yml)
        open(yml_path, "w", encoding="utf-8").write(yml)

        rebuilt = os.path.join(tmp, "rebuilt.apk")
        build_cmd = ["java", "-jar", apktool, "b"]
        if os.environ.get("APKTOOL_FRAMEWORK"):
            build_cmd += ["--frame-path", os.environ["APKTOOL_FRAMEWORK"]]
        run(build_cmd + [decoded, "-o", rebuilt], stdout=subprocess.DEVNULL)
        with zipfile.ZipFile(rebuilt) as z:
            new_manifest = z.read("AndroidManifest.xml")

        # Réinjection dans l’APK officiel : seule cette entrée change. / Reinjection into the official APK: only this entry changes.
        unsigned = os.path.join(tmp, "unsigned.apk")
        with zipfile.ZipFile(src) as zin, zipfile.ZipFile(unsigned, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if re.fullmatch(r"META-INF/.*\.(SF|RSA|DSA|EC|MF)", item.filename):
                    continue  # anciennes signatures / old signatures
                data = new_manifest if item.filename == "AndroidManifest.xml" else zin.read(item.filename)
                zout.writestr(item, data)

        aligned = os.path.join(tmp, "aligned.apk")
        run(["zipalign", "-f", "-p", "4", unsigned, aligned])
        run([
            "apksigner", "sign",
            "--ks", keystore,
            "--ks-pass", "pass:" + os.environ["KEYSTORE_PASSWORD"],
            "--ks-key-alias", os.environ.get("KEY_ALIAS", "cortex"),
            "--key-pass", "pass:" + os.environ.get("KEY_PASSWORD", os.environ["KEYSTORE_PASSWORD"]),
            "--out", dst, aligned,
        ])

    # Vérifications / Verification
    run(["apksigner", "verify", "--verbose", dst], stdout=subprocess.DEVNULL)
    badging = subprocess.check_output(["aapt", "dump", "badging", dst], text=True)
    for perm in PERMISSIONS:
        if perm not in badging:
            raise SystemExit(f"vérification échouée, permission absente : {perm} / verification failed, permission missing: {perm}")
    if new_name not in badging:
        raise SystemExit(f"vérification échouée, version {new_name} absente du badging / verification failed, version {new_name} missing from the badging")
    print(f"OK : {dst} (version {new_name}, permissions Shizuku, CortexService exporté)")
    print(f"OK: {dst} (version {new_name}, Shizuku permissions, CortexService exported)")


if __name__ == "__main__":
    main()
