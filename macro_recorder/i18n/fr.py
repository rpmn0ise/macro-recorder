"""Textes français (langue par défaut et de repli)."""

STRINGS = {
    'app.data_unavailable': 'Dossier de données inaccessible :\n{error}',
    'app.already_open': "L'application est déjà ouverte.",
    'app.capture_failed': 'Capture clavier/souris impossible :\n{error}',
    'app.error': 'Erreur',
    'app.log_hint': 'Détails dans le journal :\n{path}',
    'action.record': 'Enregistrer',
    'action.play': 'Lecture',
    'action.pause': 'Pause',
    'action.stop': "Arrêt d'urgence",
    'action.color': 'Attente de couleur',
    'hotkey.need_modifier': 'Ajoute Ctrl, Alt ou Maj (ou utilise une touche F ou du pavé numérique).',
    'hotkey.used_by_action': 'Déjà utilisé par « {name} ».',
    'hotkey.used_by_macro': 'Déjà utilisé par la macro « {name} ».',
    'hotkey.single_letter': 'Une lettre seule ne peut pas être un raccourci global : elle serait bloquée partout. Ajoute Ctrl, Alt ou Maj.',
    'hotkey.distinct': 'Chaque raccourci doit utiliser une touche différente.',
    'mod.ctrl': 'Ctrl',
    'mod.alt': 'Alt',
    'mod.shift': 'Maj',
    'mod.win': 'Win',
    'key.backspace': 'Retour arrière',
    'key.tab': 'Tab',
    'key.enter': 'Entrée',
    'key.shift': 'Maj',
    'key.ctrl': 'Ctrl',
    'key.alt': 'Alt',
    'key.pause': 'Pause',
    'key.capslock': 'Verr. maj',
    'key.esc': 'Échap',
    'key.space': 'Espace',
    'key.pageup': 'Page préc.',
    'key.pagedown': 'Page suiv.',
    'key.end': 'Fin',
    'key.home': 'Origine',
    'key.left': 'Gauche',
    'key.up': 'Haut',
    'key.right': 'Droite',
    'key.down': 'Bas',
    'key.printscreen': 'Impr. écran',
    'key.insert': 'Inser',
    'key.delete': 'Suppr',
    'key.lwin': 'Win',
    'key.rwin': 'Win droite',
    'key.menu': 'Menu',
    'key.numpad': 'Pavé {digit}',
    'key.numlock': 'Verr. num',
    'key.scrolllock': 'Arrêt défil',
    'key.lshift': 'Maj',
    'key.rshift': 'Maj droite',
    'key.lctrl': 'Ctrl',
    'key.rctrl': 'Ctrl droite',
    'key.lalt': 'Alt',
    'key.ralt': 'Alt droite',
    'button.left': 'gauche',
    'button.title.left': 'Gauche',
    'button.right': 'droit',
    'button.title.right': 'Droit',
    'button.middle': 'milieu',
    'button.title.middle': 'Milieu',
    'button.x1': 'latéral 1',
    'button.title.x1': 'Latéral 1',
    'button.x2': 'latéral 2',
    'button.title.x2': 'Latéral 2',
    'label.held': '  · maintenu {ms} ms',
    'label.move': 'Déplacement ({x}, {y})',
    'label.move_rel': 'Mouvement relatif ({dx}, {dy})',
    'label.click': 'Clic {button} ({x}, {y}){held}',
    'label.mouse_down': 'Enfoncer clic {button} ({x}, {y})',
    'label.mouse_up': 'Relâcher clic {button} ({x}, {y})',
    'label.key_tap': 'Touche {key}{held}',
    'label.key_down': 'Enfoncer {key}',
    'label.key_up': 'Relâcher {key}',
    'label.scroll': 'Molette {amount}',
    'label.hscroll': 'Molette horizontale {amount}',
    'label.color_continue': 'Attendre la couleur #{color} en ({x}, {y})  · {seconds} s, puis continuer',
    'label.color_stop': 'Attendre la couleur #{color} en ({x}, {y})  · {seconds} s, sinon arrêt',
    'label.loop_start': 'Répéter × {times}',
    'label.loop_end': 'Fin de la répétition',
    'label.run_macro': 'Lancer « {name} » × {times}',
    'label.unknown_macro': 'macro ?',
    'label.wait': 'Attendre',
    'macro.default_name': 'Nouvelle macro',
    'macro.unnamed': 'Sans nom',
    'macro.copy_name': '{name} (copie)',
    'macro.restored_name': '{name} (restaurée)',
    'macro.recovered_name': '{name} (récupérée)',
    'macro.training_name': "Macro d'entraînement",
    'error.unknown_action': 'action inconnue ou mal formée',
    'error.bad_value': 'valeur invalide pour « {key} »',
    'error.unknown_button': 'bouton de souris inconnu',
    'error.bad_text': "texte d'action invalide",
    'error.no_key': 'touche non définie',
    'error.format': 'format de macro non reconnu',
    'error.action_list': "liste d'actions invalide",
    'error.bad_macro': 'macro invalide : {error}',
    'error.too_big': 'fichier trop volumineux',
    'error.read': 'lecture impossible : {error}',
    'error.restored_bak': '{name} : restaurée depuis la copie de secours',
    'error.id_exists': 'une macro avec cet identifiant existe déjà',
    'error.backup_big': 'sauvegarde trop volumineuse',
    'error.backup_bad': 'sauvegarde illisible : {error}',
    'player.finished': 'Lecture terminée',
    'player.stopped': 'Lecture arrêtée',
    'player.error': 'Erreur de lecture : {error}',
    'player.missing_macro': 'Macro introuvable : « {name} »',
    'player.recursion': "« {name} » s'appelle elle-même : lecture arrêtée",
    'player.color_timeout': 'Couleur #{color} non apparue en ({x}, {y})',
    'win.refused': "Windows a refusé l'événement (fenêtre lancée en administrateur ?)",
    'win.hook_failed': 'installation du hook impossible',
    'win.raw_failed': 'Raw Input indisponible',
    'win.thread_timeout': 'le thread de capture ne répond pas',
    'capture.title': 'Erreur de capture',
    'capture.message': 'Un problème est survenu pendant la capture : des actions peuvent manquer.\n{error}',
    'capture.color_unreadable': "Couleur illisible sous la souris : l'attente n'a pas été ajoutée.",
    'status.ready': 'Prêt',
    'status.settings_not_saved': 'Paramètres non sauvegardés : {error}',
    'status.tutorial_blocked': 'Arrête la lecture ou la programmation avant de lancer le tutoriel.',
    'status.settings_saved': 'Paramètres enregistrés',
    'status.files_to_check': '{count} fichier(s) à vérifier : {error}',
    'status.exported': 'Macro exportée',
    'status.imported': 'Macro importée. Vérifie ses actions avant de la lancer.',
    'status.backed_up': '{count} macro(s) sauvegardée(s)',
    'status.restored': '{added} macro(s) restaurée(s), {same} déjà présente(s)',
    'status.select_lines': 'Sélectionne les lignes à répéter.',
    'status.cuts_loop': 'La sélection coupe une répétition existante.',
    'status.select_one': 'Sélectionne une seule action.',
    'status.color_added': 'Attente de couleur ajoutée',
    'status.recording': 'Enregistrement…',
    'status.recorded': '{count} actions enregistrées',
    'status.nothing_recorded': 'Aucune action enregistrée',
    'status.schedule_cancelled': 'Programmation annulée',
    'status.schedule_sleep': "Lecture programmée ignorée (PC en veille à l'heure prévue)",
    'status.schedule_busy': "Lecture programmée ignorée : l'outil était occupé",
    'status.recovery_failed': 'Sauvegarde de secours impossible : {error}',
    'status.tutorial_recording': 'Tutoriel : enregistrement (simulation)',
    'status.tutorial_playing': 'Tutoriel : lecture (simulation)',
    'status.tutorial': 'Tutoriel en cours',
    'status.countdown': 'Départ dans {seconds} s…',
    'status.recording_count': 'Enregistrement… {count} actions',
    'status.recording_paused': 'Enregistrement en pause',
    'status.playback_paused': 'Lecture en pause',
    'status.waiting_target': 'En attente de {process}…',
    'status.progress': '{name} · passage {pass_} · action {index}',
    'status.scheduled': '{name} dans {clock}',
    'status.target': '{text}  ·  cible : {process}',
    'main.favorite': 'Favori',
    'main.name_placeholder': 'Nom de la macro',
    'main.hotkey': 'Raccourci…',
    'main.hotkey_tip': "Touche qui lance cette macro depuis n'importe où",
    'main.macro_menu': 'Macro ▾',
    'main.duplicate': 'Dupliquer',
    'main.set_folder': 'Ranger dans un dossier…',
    'main.export': 'Exporter…',
    'main.delete': 'Supprimer',
    'main.description_placeholder': 'Description (facultative)',
    'main.record': '●  Enregistrer',
    'main.finish': '■  Terminer',
    'main.play': '▶  Lecture',
    'main.pause': '⏸  Pause',
    'main.stop': '■  Arrêter',
    'main.clicks_only': 'Clics seulement',
    'main.clicks_only_tip': 'Enregistrer les clics et les touches, sans les déplacements.\nLe temps entre les actions est conservé.',
    'main.minibar': 'Mini-barre',
    'main.schedule': 'Programmer…',
    'main.cancel_schedule': 'Annuler la programmation',
    'main.add': 'Ajouter',
    'main.edit': 'Modifier',
    'main.repeat': 'Répéter…',
    'main.repeat_tip': 'Répéter les lignes sélectionnées',
    'main.insert': '● Insérer',
    'main.insert_tip': 'Enregistrer un passage après la ligne sélectionnée',
    'main.accelerate': 'Accélérer…',
    'main.delete_tip': 'Suppr',
    'main.undo_tip': 'Annuler (Ctrl+Z)',
    'main.redo_tip': 'Rétablir (Ctrl+Y)',
    'main.hide_moves': 'Masquer les déplacements',
    'main.repetition': 'RÉPÉTITION',
    'main.mode_count': 'Nombre de fois',
    'main.mode_forever': "En boucle jusqu'à l'arrêt",
    'main.speed': 'Vitesse × ',
    'main.gap': 'Pause entre : ',
    'main.guide': "Guide d'utilisation",
    'main.settings': 'Paramètres',
    'main.back': '←  Retour aux macros',
    'main.library_title': 'BIBLIOTHÈQUE',
    'main.search': 'Rechercher…  (Ctrl+F)',
    'main.sort_name': 'Trier par nom',
    'main.sort_recent': "Récentes d'abord",
    'main.new_macro': '+  Nouvelle macro',
    'main.library_menu': 'Bibliothèque ▾',
    'main.import': 'Importer une macro…',
    'main.backup': 'Sauvegarde complète…',
    'main.restore': 'Restaurer une sauvegarde…',
    'main.trash': 'Corbeille…',
    'tray.open': 'Ouvrir',
    'tray.record': 'Enregistrer / terminer',
    'tray.stop': 'Arrêter',
    'tray.quit': 'Quitter',
    'tray.still_running': "Toujours actif près de l'horloge.",
    'menu.favorite_add': 'Ajouter aux favoris',
    'menu.favorite_remove': 'Retirer des favoris',
    'menu.play': 'Lire',
    'menu.edit': 'Modifier…',
    'menu.delay': 'Changer le délai…',
    'menu.color_before': 'Attendre une couleur avant ce clic…',
    'menu.repeat': 'Répéter la sélection…',
    'menu.record_after': 'Enregistrer après cette ligne',
    'menu.copy': 'Copier',
    'menu.cut': 'Couper',
    'menu.paste': 'Coller',
    'menu.up': 'Monter',
    'menu.down': 'Descendre',
    'list.duration': 'Durée : {time}',
    'list.hidden': '{count} déplacements masqués  ·  {text}',
    'list.none': 'Aucune macro.\n\nClique sur « Nouvelle macro » ou appuie directement sur {record} pour enregistrer.',
    'list.empty': """Cette macro est vide.

1. {record} : démarrer l'enregistrement
2. Fais tes actions ({color} : attendre la couleur sous la souris)
3. {record} : terminer
4. {play} : rejouer   ·   {stop} : arrêt d'urgence""",
    'table.number': '#',
    'table.time': 'Temps',
    'table.delay': 'Délai avant',
    'table.action': 'Action',
    'library.favorites': '★ Favoris',
    'library.no_folder': 'Sans dossier',
    'dlg.cannot_save': 'Sauvegarde impossible',
    'dlg.settings_not_saved': 'Paramètres non sauvegardés',
    'dlg.cannot_duplicate': 'Duplication impossible',
    'dlg.cannot_delete': 'Suppression impossible',
    'dlg.cannot_export': 'Export impossible',
    'dlg.cannot_import': 'Import impossible',
    'dlg.cannot_restore': 'Restauration impossible',
    'dlg.hotkey_refused': 'Raccourci refusé',
    'dlg.delete_title': 'Supprimer',
    'dlg.delete_text': 'Supprimer « {name} » ?{note}\nElle reste récupérable dans la corbeille.',
    'dlg.used_by': '\nElle est lancée par : {names}.',
    'dlg.export': 'Exporter',
    'dlg.import': 'Importer',
    'dlg.backup': 'Sauvegarde complète',
    'dlg.restore': 'Restaurer',
    'filter.macro': 'Macro (*.json)',
    'filter.archive': 'Archive (*.zip)',
    'dlg.delay_title': 'Délai',
    'dlg.delay_label': 'Délai avant ces {count} action(s), en ms :',
    'dlg.repeat_title': 'Répéter',
    'dlg.repeat_label': 'Nombre de fois :',
    'dlg.rerecord_title': 'Réenregistrer',
    'dlg.rerecord_text': 'Remplacer les actions de « {name} » ?\n(Pour ajouter un passage, utilise « Insérer ».)',
    'dlg.replace': 'Remplacer',
    'dlg.recovery_title': 'Récupération',
    'dlg.recovery_text': 'Un enregistrement interrompu a été trouvé. Le récupérer ?',
    'dlg.recover': 'Récupérer',
    'dlg.conflict_title': 'Conflit de raccourcis',
    'dlg.conflict_text': 'Ces macros utilisent une touche que tu attribues à un raccourci global :\n{list}\n\nContinuer retirera leur raccourci.',
    'dlg.conflict_yes': 'Retirer et enregistrer',
    'common.cancel': 'Annuler',
    'common.ok': 'OK',
    'common.yes': 'Oui',
    'file.folder': 'Dossier',
    'file.folder_label': 'Nom du dossier (vide = aucun) :',
    'file.look_in': 'Dossier :',
    'file.name': 'Nom :',
    'file.type': 'Type :',
    'file.save': 'Enregistrer',
    'file.open': 'Ouvrir',
    'file.overwrite_title': 'Remplacer le fichier',
    'file.overwrite_text': '{name} existe déjà. Le remplacer ?',
    'keys.press': 'Appuie sur une touche…',
    'keys.choose': 'Choisir une touche',
    'color.read_here': 'Lire la couleur en X, Y (dans 3 s)',
    'color.read_mouse': 'Prendre le point sous la souris (dans 3 s)',
    'color.picker': 'Pipette',
    'color.unreadable': 'Couleur illisible à cet endroit.',
    'type.click': 'Clic',
    'type.key_tap': 'Touche',
    'type.wait': 'Attendre',
    'type.wait_color': 'Attendre une couleur',
    'type.run_macro': 'Lancer une macro',
    'type.loop_start': 'Début de répétition',
    'type.loop_end': 'Fin de répétition',
    'type.move': 'Déplacement',
    'type.scroll': 'Molette',
    'type.mouse_down': 'Enfoncer un bouton',
    'type.mouse_up': 'Relâcher un bouton',
    'type.key_down': 'Enfoncer une touche',
    'type.key_up': 'Relâcher une touche',
    'type.move_rel': 'Mouvement relatif',
    'act.edit_title': "Modifier l'action",
    'act.add_title': 'Ajouter une action',
    'act.color_title': "Attendre l'écran avant ce clic",
    'act.keep': "Continuer quand même si elle n'apparaît pas",
    'act.notches': ' crans',
    'field.delay': 'Délai avant',
    'field.button': 'Bouton',
    'field.name': 'Touche',
    'field.macro_id': 'Macro',
    'field.x': 'X',
    'field.y': 'Y',
    'field.dx': 'Décalage X',
    'field.dy': 'Décalage Y',
    'field.hold': "Durée d'appui",
    'field.amount': 'Défilement (+ haut)',
    'field.color': 'Couleur',
    'field.tolerance': 'Tolérance',
    'field.timeout': 'Attendre au plus',
    'field.times': 'Nombre de fois',
    'field.type': 'Type',
    'act.incomplete': 'Action incomplète',
    'act.need_key': "Choisis d'abord une touche.",
    'act.need_color': "La couleur s'écrit sous la forme #RRGGBB.",
    'act.need_macro': 'Aucune autre macro à lancer.',
    'set.hotkeys': 'Raccourcis',
    'set.recording': 'Enregistrement',
    'set.moves': 'Enregistrer les déplacements de souris',
    'set.camera_never': 'Non (bureau et logiciels)',
    'set.camera_right': 'Pendant le clic droit (ex. Roblox)',
    'set.camera_always': 'Toujours (vue subjective / Shift Lock)',
    'set.alt_tab': 'Ne pas enregistrer les Alt+Tab',
    'set.precision': 'Précision des déplacements',
    'set.camera': 'Caméra (jeux)',
    'set.countdown': 'Compte à rebours',
    'set.playback': 'Lecture et cible',
    'set.use_target': 'Cibler un processus précis',
    'set.target_placeholder': 'ex. notepad.exe',
    'set.focus': "Mettre en attente si la cible n'est pas au premier plan",
    'set.relative': 'Recaler les clics si la fenêtre cible a bougé',
    'set.target': 'Processus cible',
    'set.comfort': 'Confort',
    'set.sounds': 'Sons au début et à la fin',
    'set.minibar': 'Afficher la mini-barre',
    'set.tray': "Fermer la fenêtre la réduit près de l'horloge",
    'set.language': 'Langue',
    'set.save': 'Enregistrer les paramètres',
    'set.need_target': 'Choisis ou saisis un processus, ou désactive le ciblage.',
    'hk.title': 'Raccourci de la macro',
    'hk.run': 'Lancer « {name} » avec :',
    'hk.remove': 'Retirer le raccourci',
    'acc.title': 'Accélérer la macro',
    'acc.note': """Retire les trajets de souris et plafonne les attentes.
Les chargements (2 s et plus) et les attentes ajoutées sont conservés.""",
    'acc.repeat': 'Clic répété au même endroit',
    'acc.change': 'Clic ailleurs (menu possible)',
    'sch.title': 'Programmer la lecture',
    'sch.intro': "« {name} » démarrera (laisse l'outil ouvert et le PC allumé) :",
    'sch.in': 'Dans un délai',
    'sch.at': 'À une heure précise',
    'sch.when': 'Quand',
    'sch.delay': 'Délai',
    'sch.time': 'Heure',
    'trash.title': 'Corbeille',
    'trash.choose': 'Sélectionne les macros à restaurer.',
    'trash.empty': 'La corbeille est vide.',
    'mini.record': 'Enregistrer / terminer',
    'mini.play': 'Lecture',
    'mini.pause': 'Pause',
    'mini.stop': 'Arrêter',
    'mini.show': 'Ouvrir la fenêtre',
    'practice.title': "Zone d'entraînement",
    'practice.note': "Simulation : rien n'est envoyé à Windows.",
    'practice.button': 'Bouton {number}',
    'practice.menu': 'Ouvrir le menu',
    'practice.ok': 'Valider',
    'coach.quit': 'Quitter',
    'coach.skip': 'Passer',
    'coach.restart': 'Recommencer',
    'coach.next': 'Suivant',
    'coach.start': 'Commencer',
    'coach.done': 'Terminer',
    'guide.tutorials': 'Tutoriels interactifs',
    'guide.search': 'Chercher dans le guide…',
    'tuto.bases.title': 'Prise en main',
    'tuto.bases.summary': 'Créer, enregistrer, rejouer, arrêter et ajuster une macro.',
    'tuto.bases.welcome.title': 'Bienvenue dans Macro Recorder',
    'tuto.bases.welcome.text': "Cette formation présente les fonctions essentielles. Elle dure environ trois minutes.<br><br>Elle utilise une macro d'entraînement qui n'est pas enregistrée dans votre bibliothèque. Vous pouvez la quitter à tout moment et la reprendre depuis le guide d'utilisation.",
    'tuto.bases.create.title': 'Créer une macro',
    'tuto.bases.create.text': 'Cliquer sur <b>Nouvelle macro</b>.',
    'tuto.bases.record.title': "Démarrer l'enregistrement",
    'tuto.bases.record.text': 'Cliquer sur <b>Enregistrer</b>, ou appuyer sur <b>{record}</b>.',
    'tuto.bases.act.title': 'Effectuer les actions',
    'tuto.bases.act.text': "Dans la zone d'entraînement, cliquer sur les boutons <b>1</b>, <b>2</b> puis <b>3</b>.<br>Le délai entre chaque clic est mesuré.",
    'tuto.bases.finish.title': "Terminer l'enregistrement",
    'tuto.bases.finish.text': 'Cliquer sur <b>Terminer</b>, ou appuyer sur <b>{record}</b>.',
    'tuto.bases.list.title': 'La liste des actions',
    'tuto.bases.list.text': "Chaque ligne indique l'instant, le délai qui précède et l'action effectuée. La macro est sauvegardée automatiquement.",
    'tuto.bases.replay.title': 'Rejouer la macro',
    'tuto.bases.replay.text': "Cliquer sur <b>Lecture</b>, ou appuyer sur <b>{play}</b>. Observer le curseur dans la zone d'entraînement.",
    'tuto.bases.stop.title': "Arrêt d'urgence",
    'tuto.bases.stop.text': "La macro peut se répéter sans fin. Cliquer sur <b>Lecture</b>, puis l'interrompre avec <b>Arrêter</b> ou la touche <b>{stop}</b>.<br>Cette touche fonctionne depuis n'importe quel programme.",
    'tuto.bases.delay.title': 'Ajuster un délai',
    'tuto.bases.delay.text': '<b>Double-cliquer</b> sur une valeur de la colonne « Délai avant », saisir un autre nombre, puis valider avec Entrée.',
    'tuto.bases.end.title': 'Formation terminée',
    'tuto.bases.end.text': "Les fonctions essentielles sont acquises.<br><br>Des chapitres complémentaires (attente de couleur, répétitions, rangement, paramètres) sont disponibles dans le <b>Guide d'utilisation</b>.",
    'tuto.couleur.title': 'Attendre une couleur',
    'tuto.couleur.summary': "Ne cliquer qu'une fois le menu réellement affiché.",
    'tuto.couleur.why.title': 'Pourquoi attendre une couleur',
    'tuto.couleur.why.text': "Un menu peut mettre plus ou moins de temps à s'ouvrir. Au lieu d'un délai fixe, la macro peut attendre qu'une couleur précise apparaisse à l'écran.",
    'tuto.couleur.record.title': "Démarrer l'enregistrement",
    'tuto.couleur.record.text': 'Cliquer sur <b>Enregistrer</b>, ou appuyer sur <b>{record}</b>.',
    'tuto.couleur.open.title': 'Ouvrir le menu',
    'tuto.couleur.open.text': "Cliquer sur <b>Ouvrir le menu</b> et patienter jusqu'à l'apparition du bouton <b>Valider</b>.",
    'tuto.couleur.mark.title': 'Marquer la couleur',
    'tuto.couleur.mark.text': 'Placer la souris sur le bouton vert <b>Valider</b>, sans cliquer, puis appuyer sur <b>{color}</b>.',
    'tuto.couleur.click.title': 'Cliquer et terminer',
    'tuto.couleur.click.text': 'Cliquer sur <b>Valider</b>, puis terminer avec <b>{record}</b> ou le bouton <b>Terminer</b>.',
    'tuto.couleur.check.title': 'Vérifier en lecture',
    'tuto.couleur.check.text': "Cliquer sur <b>Lecture</b>. La macro attend l'apparition du bouton vert avant de cliquer.",
    'tuto.couleur.end.title': 'Chapitre terminé',
    'tuto.couleur.end.text': "Sur un écran réel, choisir un point dont la couleur n'existe que lorsque le menu est ouvert.",
    'tuto.boucles.title': 'Répéter des actions',
    'tuto.boucles.summary': "Créer un bloc répété à l'intérieur d'une macro.",
    'tuto.boucles.select.title': 'Sélectionner les lignes',
    'tuto.boucles.select.text': 'Cliquer sur la première ligne, puis, en maintenant <b>Maj</b>, sur la dernière.',
    'tuto.boucles.create.title': 'Créer la répétition',
    'tuto.boucles.create.text': 'Cliquer sur <b>Répéter…</b>, indiquer le nombre de passages et valider.',
    'tuto.boucles.check.title': 'Vérifier en lecture',
    'tuto.boucles.check.text': 'Cliquer sur <b>Lecture</b> et observer le bloc se répéter.',
    'tuto.boucles.end.title': 'Chapitre terminé',
    'tuto.boucles.end.text': 'Les réglages de répétition situés sous la liste répètent, eux, la macro entière.',
    'tuto.rangement.title': 'Ranger ses macros',
    'tuto.rangement.summary': 'Favoris et dossiers.',
    'tuto.rangement.star.title': 'Ajouter aux favoris',
    'tuto.rangement.star.text': "Cliquer sur l'étoile située à gauche du nom.",
    'tuto.rangement.folder.title': 'Créer un dossier',
    'tuto.rangement.folder.text': 'Ouvrir <b>Macro ▾</b>, choisir <b>Ranger dans un dossier…</b>, saisir un nom et valider.',
    'tuto.rangement.library.title': 'La bibliothèque',
    'tuto.rangement.library.text': 'La macro apparaît dans les favoris. La recherche porte sur le nom, la description et le dossier. Le menu <b>Bibliothèque</b> permet la sauvegarde complète.',
    'tuto.parametres.title': 'Paramètres',
    'tuto.parametres.summary': 'Raccourcis, enregistrement, lecture et confort.',
    'tuto.parametres.open.title': 'Ouvrir les paramètres',
    'tuto.parametres.open.text': 'Cliquer sur <b>Paramètres</b>.',
    'tuto.parametres.overview.title': "Vue d'ensemble",
    'tuto.parametres.overview.text': "<b>Raccourcis</b> : touches globales.<br><b>Enregistrement</b> : déplacements, caméra des jeux, compte à rebours.<br><b>Lecture et cible</b> : programme visé.<br><b>Confort</b> : sons, mini-barre, icône près de l'horloge, langue.<br><br>Aucune modification n'est appliquée pendant la formation.",
    'tuto.parametres.back.title': 'Revenir aux macros',
    'tuto.parametres.back.text': 'Cliquer sur <b>Retour aux macros</b>.',
    'guide.quickstart.title': 'Démarrage rapide',
    'guide.quickstart.body': """
<p><b>Nouveau sur l'outil ?</b> Lance le tutoriel « Prise en main », en haut de cette page.</p>
<p>Macro Recorder enregistre tes clics et tes touches, puis les rejoue autant de fois que tu veux.</p>
<ol>
<li>Clique sur <b>Nouvelle macro</b> et donne-lui un nom.</li>
<li>Appuie sur <b>{record}</b> (ou sur le bouton Enregistrer).</li>
<li>Fais tes actions dans le logiciel ou le jeu.</li>
<li>Appuie de nouveau sur <b>{record}</b> pour terminer.</li>
<li>Appuie sur <b>{play}</b> pour rejouer. <b>{stop}</b> arrête tout immédiatement.</li>
</ol>
<p>Tout est sauvegardé automatiquement. Pour un premier essai, utilise le Bloc-notes.</p>
""",
    'guide.screen.title': "L'écran principal",
    'guide.screen.body': """
<h3>À gauche</h3>
<p>La bibliothèque (recherche, tri, dossiers), puis les boutons Nouvelle macro, Bibliothèque,
Paramètres et Guide.</p>
<h3>Au centre</h3>
<ul>
<li>Le nom, la description, le favori, le raccourci et le menu Macro.</li>
<li>Les boutons Enregistrer, Lecture, Pause et Arrêter.</li>
<li>La liste des actions, avec pour chacune l'instant, le délai avant et sa description.</li>
<li>Les outils d'édition, puis les réglages de répétition et la durée.</li>
</ul>
<h3>En bas</h3>
<p>L'état en cours (point rouge : enregistrement, orange : lecture, jaune : attente) les raccourcis et le numéro de version.</p>
""",
    'guide.record.title': 'Enregistrer',
    'guide.record.body': """
<ul>
<li><b>{record}</b> démarre et termine. <b>{pause}</b> met en pause : le temps de pause n'est pas compté.</li>
<li>Les clics gauche, droit, milieu et latéraux, la molette, les touches et les touches maintenues
sont enregistrés, avec les délais réels.</li>
<li><b>Clics seulement</b> : la souris n'est plus suivie, mais le temps entre les clics est gardé.</li>
<li>Lancé avec {record} depuis un autre programme sur une macro déjà remplie, l'enregistrement crée
une <b>nouvelle</b> macro. Avec le bouton, une confirmation est demandée avant de remplacer.</li>
<li><b>● Insérer</b> ajoute un passage après la ligne sélectionnée, sans rien effacer.</li>
<li>Les actions faites dans la fenêtre de Macro Recorder ne sont pas enregistrées.</li>
<li>Si l'outil se ferme pendant un enregistrement, il propose de le récupérer au lancement suivant.</li>
</ul>
""",
    'guide.replay.title': 'Rejouer',
    'guide.replay.body': """
<ul>
<li><b>{play}</b> lance la macro affichée, <b>{pause}</b> met en pause et reprend.</li>
<li><b>{stop}</b> est l'arrêt d'urgence : touches et boutons sont relâchés.</li>
<li><b>Répétition</b> : un nombre de fois, ou en boucle jusqu'à l'arrêt.</li>
<li><b>Vitesse</b> : multiplie les délais et les durées d'appui (un appui dure au moins 30 ms).</li>
<li><b>Pause entre</b> : attente entre deux passages, non modifiée par la vitesse.</li>
<li><b>Programmer…</b> : démarrer dans quelques minutes ou à une heure donnée. L'outil doit rester
ouvert, le PC allumé et la session déverrouillée.</li>
</ul>
""",
    'guide.color.title': 'Attendre une couleur',
    'guide.color.body': """
<p>C'est le meilleur moyen de ne plus cliquer avant qu'un menu soit ouvert : la macro attend que
l'écran ait la bonne couleur à un endroit précis.</p>
<h3>Pendant l'enregistrement</h3>
<ol>
<li>Ouvre ton menu.</li>
<li>Pose la souris sur un élément qui n'existe que quand le menu est affiché.</li>
<li>Appuie sur <b>{color}</b> (un bip confirme), puis clique.</li>
</ol>
<h3>Sur une macro existante</h3>
<ol>
<li>Clic droit sur un clic, puis <b>Attendre une couleur avant ce clic</b>.</li>
<li>Appuie sur <b>Lire la couleur en X, Y</b> : la fenêtre devient invisible pendant 3 secondes.</li>
<li>Ouvre le menu pendant ce temps, puis valide.</li>
</ol>
<h3>Réglages</h3>
<ul>
<li><b>Tolérance</b> : écart accepté. Augmente-la pour un élément animé ou survolé.</li>
<li><b>Attendre au plus</b> : passé ce délai, la lecture s'arrête (ou continue, au choix).</li>
<li>Le plein écran exclusif peut empêcher la lecture des couleurs : joue en fenêtré.</li>
</ul>
""",
    'guide.edit.title': 'Modifier les actions',
    'guide.edit.body': """
<ul>
<li><b>Double-clic</b> sur « Délai avant » pour changer un délai, ailleurs pour modifier l'action.</li>
<li><b>Ajouter</b> : clic, touche, attente, couleur, molette, déplacement, autre macro…</li>
<li><b>Clic droit</b> : délai de plusieurs lignes, copier, couper, coller (aussi d'une macro à
l'autre), dupliquer, répéter, monter, descendre, supprimer.</li>
<li>Ctrl ou Maj + clic sélectionne plusieurs lignes.</li>
<li><b>Masquer les déplacements</b> allège la liste. Les déplacements restent dans la macro.</li>
<li>↶ et ↷ annulent et rétablissent.</li>
</ul>
""",
    'guide.chain.title': 'Répéter et enchaîner',
    'guide.chain.body': """
<h3>Répéter un bloc</h3>
<p>Sélectionne des lignes, clique sur <b>Répéter…</b> et choisis le nombre de fois. Deux repères
apparaissent ; les lignes entre les deux sont en retrait. Les blocs peuvent s'imbriquer.</p>
<h3>Lancer une autre macro</h3>
<p><b>Ajouter</b>, type <b>Lancer une macro</b>. La macro appelée utilise ses actions, mais pas ses
propres réglages de répétition ou de vitesse. Une macro ne peut pas s'appeler elle-même.</p>
""",
    'guide.accelerate.title': 'Accélérer',
    'guide.accelerate.body': """
<p><b>Accélérer…</b> retire les trajets de souris et plafonne les attentes :</p>
<ul>
<li><b>Clic répété au même endroit</b> : délai court (180 ms proposés).</li>
<li><b>Clic ailleurs</b> : délai plus long, car un menu a pu s'ouvrir (600 ms proposés).</li>
</ul>
<p>Les attentes de 2 s ou plus, les attentes ajoutées, les durées d'appui, les glisser-déposer et la
caméra sont conservés. Duplique la macro avant si tu veux garder l'original.</p>
""",
    'guide.organize.title': 'Ranger ses macros',
    'guide.organize.body': """
<ul>
<li>☆ met en favori. <b>Macro ▾ &gt; Ranger dans un dossier</b> crée ou choisit un dossier.</li>
<li>La recherche porte sur le nom, la description et le dossier. Tri par nom ou usage récent.</li>
<li><b>Bibliothèque ▾</b> : importer une macro, <b>sauvegarde complète</b> (.zip), restauration
(qui n'écrase rien) et corbeille.</li>
<li>La sauvegarde complète contient les macros, pas les paramètres.</li>
<li>Vérifie les actions d'une macro reçue de quelqu'un avant de la lancer : elle agit comme toi.</li>
</ul>
""",
    'guide.hotkeys.title': 'Raccourcis',
    'guide.hotkeys.body': """
<table cellpadding="6">
<tr><td><b>{record}</b></td><td>Enregistrer / terminer</td></tr>
<tr><td><b>{play}</b></td><td>Lecture</td></tr>
<tr><td><b>{pause}</b></td><td>Pause / reprise</td></tr>
<tr><td><b>{stop}</b></td><td>Arrêt d'urgence, annule aussi compte à rebours et programmation</td></tr>
<tr><td><b>{color}</b></td><td>Attente de couleur (pendant l'enregistrement)</td></tr>
</table>
<p>Ils fonctionnent même quand un autre programme est au premier plan, et se changent dans
Paramètres. Une lettre seule est refusée. <b>Raccourci…</b>, en haut d'une macro, lui donne sa propre touche : Ctrl, Alt ou Maj
avec une touche, ou une touche F ou du pavé numérique.</p>
<h3>Dans la fenêtre</h3>
<p>Ctrl+N nouvelle macro · Ctrl+F recherche · Ctrl+Z / Ctrl+Y annuler, rétablir ·
Ctrl+C / X / V copier, couper, coller · Ctrl+D dupliquer · Alt+↑ / ↓ déplacer · Suppr supprimer.</p>
""",
    'guide.games.title': 'Jeux et Roblox',
    'guide.games.body': """
<ul>
<li>Pour tourner la caméra : <b>Paramètres &gt; Caméra (jeux)</b>, « Pendant le clic droit » pour
Roblox, « Toujours » en vue subjective.</li>
<li>Si le jeu tourne en administrateur, lance aussi Macro Recorder en administrateur.</li>
<li>La lecture est aveugle : garde la même taille de fenêtre et le même point de vue de départ.</li>
<li><b>Règles</b> : beaucoup de jeux en ligne encadrent les macros. Roblox interdit la triche et
l'automatisation perturbatrice. Vérifie les règles avant d'automatiser ; c'est à tes risques.
L'outil ne contourne ni anti-cheat ni détection d'inactivité.</li>
</ul>
""",
    'guide.settings.title': 'Paramètres',
    'guide.settings.body': """
<h3>Enregistrement</h3>
<ul>
<li><b>Déplacements</b> et leur <b>précision</b> (plus petit = plus fidèle, plus de lignes).</li>
<li><b>Caméra (jeux)</b> : enregistre les mouvements relatifs.</li>
<li><b>Ne pas enregistrer les Alt+Tab</b>.</li>
<li><b>Compte à rebours</b> avant de commencer.</li>
</ul>
<h3>Lecture et cible</h3>
<ul>
<li><b>Cibler un processus</b> : la lecture peut attendre que ce programme soit au premier plan, et
recaler les clics si sa fenêtre a bougé (macros enregistrées avec le ciblage actif).</li>
</ul>
<h3>Confort</h3>
<ul>
<li><b>Sons</b> au début et à la fin.</li>
<li><b>Mini-barre</b> : petite barre toujours visible, seule fenêtre séparée. Place-la hors des
zones où la macro clique.</li>
<li><b>Réduire près de l'horloge</b> à la fermeture : les raccourcis restent actifs.</li>
<li><b>Langue</b> : français ou anglais, appliquée immédiatement.</li>
</ul>
""",
    'guide.trouble.title': 'Dépannage',
    'guide.trouble.body': """
<h3>Les clics arrivent trop tôt</h3><p>Ajoute une attente de couleur, ou augmente le délai.</p>
<h3>Les clics tombent à côté</h3><p>La fenêtre a changé de taille ou de place, ou la mise à l'échelle
Windows a changé. Réenregistre, ou active le ciblage avec recalage.</p>
<h3>Rien ne se passe dans un programme</h3><p>Il tourne sans doute en administrateur : lance l'outil
de la même façon.</p>
<h3>La lecture reste « en attente »</h3><p>Le processus cible n'est pas au premier plan, ou son nom
est faux (Gestionnaire des tâches &gt; Détails).</p>
<h3>Une touche reste enfoncée</h3><p>Seul un arrêt forcé du processus peut le provoquer : appuie une
fois sur la touche.</p>
<h3>Impossible à capturer</h3><p>Ctrl+Alt+Suppr, Win+L et les demandes d'autorisation Windows.</p>
<h3>Erreur de capture</h3><p>Consulte le journal <b>macro-recorder.log</b> dans le dossier de données.</p>
""",
    'guide.privacy.title': 'Confidentialité et fichiers',
    'guide.privacy.body': """
<p>Tout reste sur ton PC : aucun compte, aucune connexion, aucune télémétrie, aucune publicité.</p>
<p>Les données sont dans <b>%APPDATA%\\MacroRecorder</b> : les macros en JSON (avec une copie de
secours .bak), la corbeille, les paramètres et le journal des erreurs.</p>
<p><b>Attention</b> : ce que tu tapes pendant un enregistrement est écrit tel quel dans la macro.
N'enregistre pas de mot de passe.</p>
""",
    'list.at_speed': '  (≈ {time} à × {speed})',
}
