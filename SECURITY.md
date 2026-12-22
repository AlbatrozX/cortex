# Français

# Sécurité

## Signaler un problème

Si vous trouvez un problème de sécurité dans Cortex, n’ouvrez pas de ticket public. Écrivez sur [Telegram](https://t.me/ratzgn), ou ouvrez un ticket disant seulement que vous avez trouvé quelque chose, et nous passerons en privé à partir de là. Je répondrai sous quelques jours et vous créditerai dans le journal des changements si vous le souhaitez.

## Ce que Cortex peut et ne peut pas faire à votre téléphone

**Cortex tourne dans le bac à sable de son application Android.** Tout ce qui est dans votre terminal (`apt`, `gcc`, un serveur que vous lancez) tourne comme l’utilisateur Android propre à l’application, avec les mêmes droits que l’application de terminal elle-même. Même avec `sudo` dans Ubuntu, le noyau ne voit toujours que l’utilisateur Android de l’application. Cela signifie :

- Il ne peut modifier ni Android, ni la partition système, ni le chargeur de démarrage, ni les données privées des autres applications. Il ne peut pas installer de programmes sur le téléphone lui-même, seulement dans son propre stockage.
- La désinstallation de l’application supprime tout ce qui est dans son propre stockage. Rien ne reste dans le système.
- La seule exception est `/sdcard`, votre stockage partagé (Téléchargements, photos), et seulement après que vous avez autorisé l’accès au stockage dans Android. Là, des commandes comme `rm` peuvent supprimer vos fichiers. Soyez prudent avec les commandes qui touchent `/sdcard`.

## Ce qui n’est pas une frontière de sécurité

Cortex est fait pour être pratique, pas pour isoler des programmes non fiables les uns des autres. Tout ce qui tourne dans le terminal a les mêmes droits que le terminal. Donc :

- N’exécutez pas de commandes ni de scripts auxquels vous ne faites pas confiance. Un script dans Cortex peut faire tout ce que Cortex peut faire : lire vos fichiers dans `/sdcard` (si vous avez autorisé l’accès), utiliser le réseau, supprimer votre environnement Ubuntu.
- Le menu **Settings > Permissions** active des fonctions du téléphone pour vos scripts : notifications, presse-papiers, vibration, lampe torche, lecture de l’écran, saisie de texte, envoi d’événements d’entrée, et un service d’accessibilité qui peut lire et toucher l’écran pour vous. C’est le but de `cortex-api`, mais cela signifie aussi que tout script que vous lancez peut utiliser les fonctions que vous avez activées. N’activez que celles dont vous avez besoin, et désactivez-les quand vous avez fini.
- Les serveurs que vous lancez (par exemple `nginx`, `ssh`, un serveur Python) écoutent sur le réseau de votre téléphone. Sur un Wi-Fi public, d’autres personnes peuvent essayer de s’y connecter. Utilisez des mots de passe, et arrêtez les serveurs quand vous n’en avez plus besoin.

## D’où vient Ubuntu

Le système Ubuntu de base est construit depuis les paquets officiels d’Ubuntu, vérifiés par leurs signatures, de la même façon qu’`apt` les vérifie. Cortex lui-même ne téléphone pas à la maison : il ne contacte que les serveurs dont vous avez besoin, comme les archives de paquets Ubuntu quand vous lancez `apt`.

## Signature des versions

Chaque APK de version est signé avec la même clé. Android refusera une mise à jour signée avec une clé différente, donc personne d’autre ne peut publier une fausse mise à jour de Cortex par-dessus la vôtre. Les clés de signature sont décrites dans [signing/README.md](signing/README.md) (en anglais).

---

# English

# Security

## Reporting a problem

If you find a security problem in Cortex, please don't open a public issue. Write on [Telegram](https://t.me/ratzgn), or open an issue that only says you found something and we'll take it private from there. I'll answer within a few days and credit you in the changelog if you want.

## What Cortex can and cannot do to your phone

**Cortex runs inside its Android app sandbox.** Everything inside your terminal (`apt`, `gcc`, a server you start) runs as the app's own Android user, with the same rights the terminal app itself has. Even when using `sudo` inside Ubuntu, the kernel still sees only the app's Android user. That means:

- It cannot change Android, the system partition, the bootloader or other apps' private data. It cannot install programs on the phone itself, only inside its own storage.
- Uninstalling the app removes everything in its own storage. Nothing is left in the system.
- The only exception is `/sdcard`, your shared storage (Downloads, photos), and only after you allow storage access in Android. There, commands like `rm` can delete your files. Be careful with commands that touch `/sdcard`.

## What is not a security boundary

Cortex is made to be convenient, not to isolate untrusted programs from each other. Everything that runs in the terminal has the same rights as the terminal. So:

- Don't run commands or scripts you don't trust. A script in Cortex can do everything Cortex can do: read your files in `/sdcard` (if you allowed access), use the network, delete your Ubuntu environment.
- The **Settings > Permissions** menu turns on phone features for your scripts: notifications, clipboard, vibration, torch, reading the screen, typing text, sending input events, and an accessibility service that can read and tap the screen for you. That is the point of `cortex-api`, but it also means any script you run can use the features you turned on. Turn on only the ones you need, and turn them off when you are done.
- Servers you start (for example `nginx`, `ssh`, a Python server) listen on your phone's network. On public Wi-Fi, other people can try to connect to them. Use passwords, and stop servers when you no longer need them.

## Where Ubuntu comes from

The base Ubuntu system is built from the official Ubuntu packages, verified by their signatures, the same way `apt` verifies them. Cortex itself does not phone home: it only contacts the servers you need, like the Ubuntu package archives when you run `apt`.

## Release signing

Every release APK is signed with the same key. Android will refuse an update signed with a different key, so nobody else can publish a fake Cortex update over yours. The signing keys are described in [signing/README.md](signing/README.md).
