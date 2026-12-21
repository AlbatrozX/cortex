#!/usr/bin/env python3
"""Patch minimal de l'APK officiel Cortex pour Shizuku et ses forks.

Principe (celui prouvé sur le téléphone le 21/12/2026) :
  1. apktool décode l'APK officiel ;
  2. on modifie UNIQUEMENT AndroidManifest.xml :
     - permissions moe.shizuku.manager.permission.API_V23
       et af.shizuku.plus.permission.API_V23 (détection par Shizuku
       et ses forks, pour les passerelles shell) ;
     - CortexService exported=true (relance du service en arrière-plan
       sans ouvrir l'interface) ;
     - versionCode +1 / versionName +0.0.1 (mise à jour par-dessus) ;
  3. apktool reconstruit, mais on ne garde de la reconstruction QUE le
     AndroidManifest.xml binaire, réinjecté dans l'APK officiel d'origine :
     toutes les autres entrées restent identiques à l'officiel ;
  4. zipalign + signature (keystore fourni par l'environnement, jamais
     dans le dépôt) + double vérification (aapt + apksigner verify).

Usage :
  KEYSTORE=... KEYSTORE_PASSWORD=... KEY_ALIAS=... KEY_PASSWORD=... \
  python3 scripts/patch-cortex.py Cortex-officiel.apk Cortex-Shizuku.apk

Outils requis : java + apktool.jar (APKTOOL_JAR ou ./apktool.jar),
zipalign, apksigner, aapt (Android SDK build-tools, dans le PATH).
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
SERVICE = "org.cortex.terminal.service.CortexService"


def run(cmd, **kw):
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True, **kw)


def bump_version_name(name: str) -> str:
    parts = name.split(".")
    if parts and parts[-1].isdigit():
        parts[-1] = str(int(parts[-1]) + 1)
        return ".".join(parts)
    return name + ".1"


def patch_manifest(decoded: str) -> tuple[str, str]:
    path = os.path.join(decoded, "AndroidManifest.xml")
    xml = open(path, encoding="utf-8").read()
    for perm in PERMISSIONS:
        if perm not in xml:
            tag = f'    <uses-permission android:name="{perm}"/>\n'
            xml, n = re.subn(r"(<manifest\b[^>]*>\n)", r"\1" + tag, xml, count=1)
            if n != 1:
                raise SystemExit("manifest: balise <manifest> introuvable")
    # CortexService : exported=true (attribut existant ou à ajouter)
    m = re.search(r"<service\b[^>]*" + re.escape(SERVICE) + r"[^>]*>", xml)
    if not m:
        raise SystemExit(f"manifest: service {SERVICE} introuvable")
    tag = m.group(0)
    if 'android:exported="true"' not in tag:
        if "android:exported=" in tag:
            new = re.sub(r'android:exported="[^"]*"', 'android:exported="true"', tag)
        else:
            new = tag.replace("<service ", '<service android:exported="true" ', 1)
        xml = xml.replace(tag, new, 1)
    open(path, "w", encoding="utf-8").write(xml)

    # versionCode +1 / versionName incrémenté dans apktool.yml
    yml_path = os.path.join(decoded, "apktool.yml")
    yml = open(yml_path, encoding="utf-8").read()
    code = re.search(r"versionCode:\s*'?(\d+)'?", yml)
    name = re.search(r"versionName:\s*'?([^'\n]+)'?", yml)
    if not code or not name:
        raise SystemExit("apktool.yml: versionCode/versionName introuvables")
    new_code = str(int(code.group(1)) + 1)
    new_name = bump_version_name(name.group(1).strip())
    yml = yml[: code.start(1)] + new_code + yml[code.end(1):]
    name = re.search(r"versionName:\s*'?([^'\n]+)'?", yml)
    yml = yml[: name.start(1)] + new_name + yml[name.end(1):]
    open(yml_path, "w", encoding="utf-8").write(yml)
    return new_code, new_name


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    src, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    apktool = os.environ.get("APKTOOL_JAR", "apktool.jar")
    for tool in ("java", "zipalign", "apksigner", "aapt", "aapt2"):
        if not shutil.which(tool):
            raise SystemExit(f"outil manquant dans le PATH : {tool}")
    keystore = os.environ.get("KEYSTORE", "")
    if not keystore or not os.path.isfile(keystore):
        raise SystemExit("KEYSTORE (fichier .keystore) requis, hors dépôt")

    with tempfile.TemporaryDirectory() as tmp:
        decoded = os.path.join(tmp, "decoded")
        rebuilt = os.path.join(tmp, "rebuilt.apk")
        run(["java", "-jar", apktool, "d", "-f", "-o", decoded, src])
        code, name = patch_manifest(decoded)
        print(f"version patchée : {name} (versionCode {code})")
        # NE PAS reconstruire tout l'APK avec apktool : aapt2 échoue au
        # linking des ressources Cortex (styles enum en raw string,
        # "failed linking references", run 50903185305). On compile
        # uniquement le manifest, contre android.jar + l'APK officiel
        # comme source de symboles de ressources.
        badging = subprocess.run(["aapt", "dump", "badging", src],
                                 capture_output=True, text=True, check=True).stdout
        min_sdk = re.search(r"sdkVersion:'(\d+)'", badging).group(1)
        target_sdk = re.search(r"targetSdkVersion:'(\d+)'", badging).group(1)
        import glob
        sdk = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT") or ""
        jars = sorted(glob.glob(os.path.join(sdk, "platforms", "android-*", "android.jar"))) if sdk else []
        if not jars:
            raise SystemExit("android.jar introuvable (ANDROID_HOME/platforms/android-*/android.jar)")
        run(["aapt2", "link", "-o", rebuilt,
             "-I", jars[-1], "-I", src,
             "--manifest", os.path.join(decoded, "AndroidManifest.xml"),
             "--min-sdk-version", min_sdk, "--target-sdk-version", target_sdk,
             "--version-code", code, "--version-name", name])

        # Réinjecter uniquement le manifest binaire dans l'APK officiel
        with zipfile.ZipFile(rebuilt) as z:
            manifest = z.read("AndroidManifest.xml")
        unsigned = os.path.join(tmp, "unsigned.apk")
        with zipfile.ZipFile(src) as zin, zipfile.ZipFile(
            unsigned, "w", zipfile.ZIP_DEFLATED
        ) as zout:
            for item in zin.infolist():
                if re.match(r"META-INF/.*\.(SF|RSA|DSA|EC|MF)$", item.filename):
                    continue  # anciennes signatures
                data = manifest if item.filename == "AndroidManifest.xml" \
                    else zin.read(item.filename)
                # .so et assets stockés sans compression si c'était le cas
                zout.writestr(item, data,
                              compress_type=item.compress_type)
        aligned = os.path.join(tmp, "aligned.apk")
        run(["zipalign", "-p", "-f", "4", unsigned, aligned])
        run([
            "apksigner", "sign",
            "--ks", keystore,
            "--ks-pass", "env:KEYSTORE_PASSWORD",
            "--ks-key-alias", os.environ.get("KEY_ALIAS", "cortex"),
            "--key-pass", "env:KEY_PASSWORD",
            "--out", out, aligned,
        ])

    # Double vérification
    run(["apksigner", "verify", "--verbose", out])
    badging = subprocess.run(["aapt", "dump", "badging", out],
                             capture_output=True, text=True, check=True).stdout
    perms = subprocess.run(["aapt", "dump", "permissions", out],
                           capture_output=True, text=True, check=True).stdout
    print(badging.splitlines()[0])
    for perm in PERMISSIONS:
        if perm not in perms:
            raise SystemExit(f"vérification échouée : {perm} absent")
    print("OK :", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
