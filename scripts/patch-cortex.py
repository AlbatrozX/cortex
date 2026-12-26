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
       - versionCode +1, versionName officiel inchangé (mise à jour par-dessus) ;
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
       - versionCode +1, official versionName unchanged (update over the
       previous version);
  3. aapt2 compiles only the manifest, against android.jar and the
     official APK as the resource-symbol source, without rebuilding
     resources (Apktool fails on some Cortex enum styles);
  4. the built-in update address is replaced, at the same length, with
     this fork's update.json feed, so the app never downloads the
     official APK signed with a different key;
  4. zipalign + signing (keystore provided by the environment, never
     in the repository) + double verification (aapt + apksigner verify).

Usage:
  KEYSTORE=... KEYSTORE_PASSWORD=... KEY_ALIAS=... KEY_PASSWORD=... \
    python3 scripts/patch-cortex.py Cortex-official.apk Cortex-Shizuku.apk

Required tools: java + apktool.jar (APKTOOL_JAR or ./apktool.jar),
zipalign, apksigner, aapt (Android SDK build-tools, in the PATH).
"""
import glob
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
import zlib

PERMISSIONS = [
    "moe.shizuku.manager.permission.API_V23",
    "af.shizuku.plus.permission.API_V23",
]
SERVICE_SUFFIX = "CortexService"
OFFICIAL_UPDATE_URL = b"https://api.github.com/repos/ssfuisu/cortex/releases/latest"
FORK_UPDATE_URL = b"https://albatrozx.github.io/cortex-with-shizuku/update.json"
assert len(OFFICIAL_UPDATE_URL) == len(FORK_UPDATE_URL)


def run(cmd, **kw):
    subprocess.run(cmd, check=True, **kw)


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
    # Garder le versionName officiel : le contrôle de mise à jour compare
    # 1.40.1 installé à l'étiquette v1.40.1-shizuku, puis voit 1.40.2.
    # Keep the official versionName for the same update comparison.
    return yml, new_code, name.group(1).strip()


def patch_dex(data: bytes) -> bytes:
    count = data.count(OFFICIAL_UPDATE_URL)
    if count != 1:
        raise SystemExit(f"adresse de mise à jour officielle trouvée {count} fois dans classes.dex, 1 attendue / official update address found {count} times in classes.dex, expected 1")
    patched = bytearray(data.replace(OFFICIAL_UPDATE_URL, FORK_UPDATE_URL))
    # En-tête DEX : SHA-1 sur tout sauf magic + checksum, puis Adler32
    # sur tout sauf magic + checksum + signature.
    patched[12:32] = hashlib.sha1(patched[32:]).digest()
    patched[8:12] = zlib.adler32(patched[12:]).to_bytes(4, "little")
    return bytes(patched)


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage : patch-cortex.py <APK officiel> <APK patché> / Usage: patch-cortex.py <official APK> <patched APK>")
    src, dst = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    keystore = os.environ.get("KEYSTORE")
    if not keystore or not os.path.isfile(keystore):
        raise SystemExit("KEYSTORE (fichier .keystore) requis, hors dépôt / KEYSTORE (.keystore file) required, outside the repository")
    apktool = os.environ.get("APKTOOL_JAR", "apktool.jar")
    for tool in ("java", "zipalign", "apksigner", "aapt", "aapt2"):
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
        yml, new_code, new_name = patch_yml(yml)
        open(yml_path, "w", encoding="utf-8").write(yml)

        # Compiler uniquement le manifeste. Reconstruire toutes les
        # ressources avec Apktool échoue sur les styles enum de Cortex
        # (« expected enum but got (raw string) »), alors que l'APK
        # officiel contient déjà les ressources et leurs symboles.
        badging_src = subprocess.check_output(["aapt", "dump", "badging", src], text=True)
        min_sdk = re.search(r"sdkVersion:'(\d+)'", badging_src).group(1)
        target_sdk = re.search(r"targetSdkVersion:'(\d+)'", badging_src).group(1)
        android_jar = os.environ.get("ANDROID_JAR", "")
        if not android_jar:
            sdk = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT") or ""
            jars = sorted(glob.glob(os.path.join(sdk, "platforms", "android-*", "android.jar"))) if sdk else []
            android_jar = jars[-1] if jars else ""
        if not android_jar or not os.path.isfile(android_jar):
            raise SystemExit("android.jar introuvable (ANDROID_JAR ou ANDROID_HOME/platforms/android-*/android.jar) / android.jar not found")
        rebuilt = os.path.join(tmp, "manifest-only.apk")
        run(["aapt2", "link", "-o", rebuilt,
             "-I", android_jar, "-I", src,
             "--manifest", manifest_path,
             "--min-sdk-version", min_sdk,
             "--target-sdk-version", target_sdk,
             "--version-code", new_code,
             "--version-name", new_name])
        with zipfile.ZipFile(rebuilt) as z:
            new_manifest = z.read("AndroidManifest.xml")

        # Réinjection dans l'APK officiel : manifeste et adresse de mise
        # à jour changent, tout le reste reste identique, compression
        # d'origine comprise (bootstrap stocké sans compression).
        unsigned = os.path.join(tmp, "unsigned.apk")
        dex_patched = False
        with zipfile.ZipFile(src) as zin, zipfile.ZipFile(unsigned, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if re.fullmatch(r"META-INF/.*\.(SF|RSA|DSA|EC|MF)", item.filename):
                    continue  # anciennes signatures / old signatures
                data = zin.read(item.filename)
                if item.filename == "AndroidManifest.xml":
                    data = new_manifest
                elif item.filename == "classes.dex":
                    data = patch_dex(data)
                    dex_patched = True
                zout.writestr(item, data, compress_type=item.compress_type)
        if not dex_patched:
            raise SystemExit("classes.dex introuvable dans l'APK officiel / classes.dex not found in the official APK")

        aligned = os.path.join(tmp, "aligned.apk")
        run(["zipalign", "-f", "-p", "4", unsigned, aligned])
        run([
            "apksigner", "sign",
            "--ks", keystore,
            "--ks-pass", "env:KEYSTORE_PASSWORD",
            "--ks-key-alias", os.environ.get("KEY_ALIAS", "cortex"),
            "--key-pass", "env:KEY_PASSWORD",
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
    with zipfile.ZipFile(dst) as z:
        dex = z.read("classes.dex")
    if FORK_UPDATE_URL not in dex or OFFICIAL_UPDATE_URL in dex:
        raise SystemExit("vérification échouée, adresse de mise à jour du fork absente / verification failed, fork update address missing")
    print(f"OK : {dst} (version {new_name}, code {new_code}, permissions Shizuku, CortexService exporté, mise à jour du fork)")
    print(f"OK: {dst} (version {new_name}, Shizuku permissions, CortexService exported)")


if __name__ == "__main__":
    main()
