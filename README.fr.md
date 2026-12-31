<div align="center">

<img src="docs/images/logo.png" alt="Macro Recorder" width="120">

# Macro Recorder

### Enregistre. Rejoue. Gratuit, pour toujours.

[English](README.md) · **Français**

[![Version](https://img.shields.io/badge/version-2.3.0-E8541F)](CHANGELOG.md)
![Windows 11](https://img.shields.io/badge/Windows-11-0078D4)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Qt](https://img.shields.io/badge/UI-PySide6-41CD52?logo=qt&logoColor=white)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
![100% local](https://img.shields.io/badge/100%25-local-555555)

[![Télécharger pour Windows](https://img.shields.io/badge/T%C3%A9l%C3%A9charger-Windows-2F81F7?style=for-the-badge)](../../releases/latest)

<img src="docs/images/fr/main.png" alt="Fenêtre principale de Macro Recorder" width="900">

</div>

> **Un mot de l'auteur**
> « Je tiens à préciser : j'utilise l'IA, mais tous les choix techniques, de design et de fonctionnalités sont faits par moi ; l'IA n'a qu'un rôle de codage. » — rpmn0ise

## Présentation

Macro Recorder enregistre les clics et les touches sous Windows 11, permet de les modifier, puis les rejoue
autant de fois que nécessaire. Aucun compte, aucune connexion, aucune télémétrie, aucune publicité.

## Fonctionnalités

| | |
|---|---|
| 🔴 **Enregistrement** | Clics, molette, touches, touches maintenues, délais réels, mode « Clics seulement » |
| ▶️ **Lecture** | Nombre de passages ou boucle, vitesse réglable, lancement programmé |
| 🎯 **Attente de couleur** | La macro ne clique qu'une fois le menu réellement affiché |
| ✏️ **Édition** | Modification ligne par ligne, édition groupée, répétitions, macros enchaînées, « Accélérer » |
| 🗂️ **Organisation** | Dossiers, favoris, raccourci par macro, sauvegarde complète, corbeille |
| 🎓 **Prise en main** | Tutoriel interactif et guide intégré |
| 🌐 **Langues** | Français et anglais, changement immédiat |
| 🛑 **Sécurité** | Arrêt d'urgence, touches et boutons relâchés à l'arrêt |

## Aperçu

### Tutoriel interactif
<img src="docs/images/fr/tutorial.png" alt="Tutoriel interactif" width="800">

### Guide intégré
<img src="docs/images/fr/guide.png" alt="Guide d'utilisation" width="800">

### Paramètres
<img src="docs/images/fr/settings.png" alt="Paramètres" width="800">

## Installation

### Télécharger l'exécutable (le plus simple)

1. Ouvrir la [dernière version](../../releases/latest).
2. Dans **Assets**, télécharger `MacroRecorder.exe` (et `MacroRecorder.exe.sha256` pour le vérifier).
   Aucune installation : placer le fichier dans le dossier de son choix.
3. Vérifier l'empreinte (facultatif mais conseillé), dans PowerShell, depuis le dossier du téléchargement :
   ```powershell
   (Get-FileHash .\MacroRecorder.exe -Algorithm SHA256).Hash.ToLower()
   Get-Content .\MacroRecorder.exe.sha256
   ```
   Les deux empreintes doivent être identiques.

### Premier lancement et SmartScreen

L'exécutable n'est pas signé et installe des hooks clavier et souris : Windows ou l'antivirus peuvent
l'avertir. Si « Windows a protégé votre ordinateur » s'affiche, cliquer sur **Informations complémentaires**,
puis **Exécuter quand même**. Ne le faire que pour un fichier téléchargé depuis ce dépôt.
Si le **Contrôle intelligent des applications** bloque le fichier sans proposer ce bouton, lancer l'outil
depuis le code source.

Au premier lancement, le tutoriel s'ouvre. La langue se change dans **Paramètres > Confort > Langue**.

### Depuis le code source

Installer [Python 3.12](https://www.python.org/downloads/) (avec le lanceur `py`), télécharger le dépôt
(**Code > Download ZIP**), extraire l'archive puis double-cliquer sur `lancer.bat`. Si un dossier `.venv`
créé avec une autre version de Python existe déjà, le supprimer d'abord.
Pour compiler l'exécutable et son empreinte : `build.bat`.

## Raccourcis

| Touche (modifiable) | Action |
|---|---|
| F6 | Démarrer / terminer l'enregistrement |
| F7 | Lecture |
| F8 | Pause / reprise |
| F9 | Arrêt d'urgence |
| F10 | Pendant l'enregistrement : attendre la couleur sous la souris |

Une lettre seule ne peut pas servir de raccourci global.

## Limites et règles

- Beaucoup de jeux en ligne encadrent les macros. Roblox interdit la triche et l'automatisation perturbatrice
  ([règles de la communauté](https://about.roblox.com/community-standards)). Vérifier les règles avant
  d'automatiser : l'utilisation se fait à vos risques.
- Aucun contournement d'anti-cheat ou d'anti-inactivité, aucune injection, aucune manipulation mémoire.
- La lecture est aveugle : garder la même taille de fenêtre et le même point de vue de départ.
- Ctrl+Alt+Suppr, Win+L et les écrans d'autorisation Windows ne peuvent être ni capturés ni rejoués.
- Si l'application visée tourne en administrateur, lancer aussi Macro Recorder en administrateur.

## Vie privée

Tout reste sur le PC, dans `%APPDATA%\MacroRecorder`. Ce qui est tapé pendant un enregistrement est écrit
tel quel dans la macro : ne pas enregistrer de mot de passe.
Les erreurs sont notées dans `macro-recorder.log`, dans le même dossier (ni touches ni contenu de macro).

## Développement

```
macro_recorder/
  core/   modèle, stockage, enregistreur, lecteur, moteur (sans Qt ni Windows)
  win/    hooks, Raw Input, SendInput
  ui/     interface PySide6, guide, tutoriel
  i18n/   textes français et anglais (sans Qt)
tests/    pytest, avec un faux backend
```

```
pip install -r requirements-dev.txt
python -m pytest -q
```

Publier une version : mettre à jour `__version__`, le `CHANGELOG.md` et les README, puis pousser un tag
`vX.Y.Z`. GitHub lance les tests, compile l'exécutable et le publie dans les Releases.

## Licence

[MIT](LICENSE) © rpmn0ise. L'interface utilise Qt via PySide6, distribué sous licence LGPLv3.
