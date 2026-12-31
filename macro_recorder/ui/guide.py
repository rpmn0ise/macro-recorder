"""Guide utilisateur intégré : sommaire, recherche et pages."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                               QPushButton, QTextBrowser, QVBoxLayout, QWidget)

from ..core.hotkeys import describe
from .tutorial import CHAPTERS

# {record} {play} {pause} {stop} {color} sont remplacés par les touches configurées.
SECTIONS = [
    ("Démarrage rapide", """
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
"""),
    ("L'écran principal", """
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
<p>L'état en cours (point rouge : enregistrement, orange : lecture, jaune : attente) et les raccourcis.</p>
"""),
    ("Enregistrer", """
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
"""),
    ("Rejouer", """
<ul>
<li><b>{play}</b> lance la macro affichée, <b>{pause}</b> met en pause et reprend.</li>
<li><b>{stop}</b> est l'arrêt d'urgence : touches et boutons sont relâchés.</li>
<li><b>Répétition</b> : un nombre de fois, ou en boucle jusqu'à l'arrêt.</li>
<li><b>Vitesse</b> : multiplie les délais et les durées d'appui (un appui dure au moins 30 ms).</li>
<li><b>Pause entre</b> : attente entre deux passages, non modifiée par la vitesse.</li>
<li><b>Programmer…</b> : démarrer dans quelques minutes ou à une heure donnée. L'outil doit rester
ouvert, le PC allumé et la session déverrouillée.</li>
</ul>
"""),
    ("Attendre une couleur", """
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
"""),
    ("Modifier les actions", """
<ul>
<li><b>Double-clic</b> sur « Délai avant » pour changer un délai, ailleurs pour modifier l'action.</li>
<li><b>Ajouter</b> : clic, touche, attente, couleur, molette, déplacement, autre macro…</li>
<li><b>Clic droit</b> : délai de plusieurs lignes, copier, couper, coller (aussi d'une macro à
l'autre), dupliquer, répéter, monter, descendre, supprimer.</li>
<li>Ctrl ou Maj + clic sélectionne plusieurs lignes.</li>
<li><b>Masquer les déplacements</b> allège la liste. Les déplacements restent dans la macro.</li>
<li>↶ et ↷ annulent et rétablissent.</li>
</ul>
"""),
    ("Répéter et enchaîner", """
<h3>Répéter un bloc</h3>
<p>Sélectionne des lignes, clique sur <b>Répéter…</b> et choisis le nombre de fois. Deux repères
apparaissent ; les lignes entre les deux sont en retrait. Les blocs peuvent s'imbriquer.</p>
<h3>Lancer une autre macro</h3>
<p><b>Ajouter</b>, type <b>Lancer une macro</b>. La macro appelée utilise ses actions, mais pas ses
propres réglages de répétition ou de vitesse. Une macro ne peut pas s'appeler elle-même.</p>
"""),
    ("Accélérer", """
<p><b>Accélérer…</b> retire les trajets de souris et plafonne les attentes :</p>
<ul>
<li><b>Clic répété au même endroit</b> : délai court (180 ms proposés).</li>
<li><b>Clic ailleurs</b> : délai plus long, car un menu a pu s'ouvrir (600 ms proposés).</li>
</ul>
<p>Les attentes de 2 s ou plus, les attentes ajoutées, les durées d'appui, les glisser-déposer et la
caméra sont conservés. Duplique la macro avant si tu veux garder l'original.</p>
"""),
    ("Ranger ses macros", """
<ul>
<li>☆ met en favori. <b>Macro ▾ &gt; Ranger dans un dossier</b> crée ou choisit un dossier.</li>
<li>La recherche porte sur le nom, la description et le dossier. Tri par nom ou usage récent.</li>
<li><b>Bibliothèque ▾</b> : importer une macro, <b>sauvegarde complète</b> (.zip), restauration
(qui n'écrase rien) et corbeille.</li>
<li>La sauvegarde complète contient les macros, pas les paramètres.</li>
<li>Vérifie les actions d'une macro reçue de quelqu'un avant de la lancer : elle agit comme toi.</li>
</ul>
"""),
    ("Raccourcis", """
<table cellpadding="6">
<tr><td><b>{record}</b></td><td>Enregistrer / terminer</td></tr>
<tr><td><b>{play}</b></td><td>Lecture</td></tr>
<tr><td><b>{pause}</b></td><td>Pause / reprise</td></tr>
<tr><td><b>{stop}</b></td><td>Arrêt d'urgence, annule aussi compte à rebours et programmation</td></tr>
<tr><td><b>{color}</b></td><td>Attente de couleur (pendant l'enregistrement)</td></tr>
</table>
<p>Ils fonctionnent même quand un autre programme est au premier plan, et se changent dans
Paramètres. <b>Raccourci…</b>, en haut d'une macro, lui donne sa propre touche : Ctrl, Alt ou Maj
avec une touche, ou une touche F ou du pavé numérique.</p>
<h3>Dans la fenêtre</h3>
<p>Ctrl+N nouvelle macro · Ctrl+F recherche · Ctrl+Z / Ctrl+Y annuler, rétablir ·
Ctrl+C / X / V copier, couper, coller · Ctrl+D dupliquer · Alt+↑ / ↓ déplacer · Suppr supprimer.</p>
"""),
    ("Jeux et Roblox", """
<ul>
<li>Pour tourner la caméra : <b>Paramètres &gt; Caméra (jeux)</b>, « Pendant le clic droit » pour
Roblox, « Toujours » en vue subjective.</li>
<li>Si le jeu tourne en administrateur, lance aussi Macro Recorder en administrateur.</li>
<li>La lecture est aveugle : garde la même taille de fenêtre et le même point de vue de départ.</li>
<li><b>Règles</b> : beaucoup de jeux en ligne encadrent les macros. Roblox interdit la triche et
l'automatisation perturbatrice. Vérifie les règles avant d'automatiser ; c'est à tes risques.
L'outil ne contourne ni anti-cheat ni détection d'inactivité.</li>
</ul>
"""),
    ("Paramètres", """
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
</ul>
"""),
    ("Dépannage", """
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
"""),
    ("Confidentialité et fichiers", """
<p>Tout reste sur ton PC : aucun compte, aucune connexion, aucune télémétrie, aucune publicité.</p>
<p>Les données sont dans <b>%APPDATA%\\MacroRecorder</b> : les macros en JSON (avec une copie de
secours .bak), la corbeille et les paramètres.</p>
<p><b>Attention</b> : ce que tu tapes pendant un enregistrement est écrit tel quel dans la macro.
N'enregistre pas de mot de passe.</p>
"""),
]


class GuidePage(QWidget):
    tutorial_requested = Signal(str)

    def __init__(self):
        super().__init__()
        self.keys: dict = {}
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(18)
        card = QFrame(objectName="card")
        grid = QGridLayout(card)
        grid.setContentsMargins(18, 14, 18, 16)
        grid.setSpacing(10)
        grid.addWidget(QLabel("Tutoriels interactifs", objectName="cardTitle"), 0, 0, 1, 3)
        self.tutorial_buttons: dict[str, QPushButton] = {}
        for i, chapter in enumerate(CHAPTERS):
            button = QPushButton(chapter.title)
            button.setFocusPolicy(Qt.NoFocus)
            button.setToolTip(chapter.summary)
            button.clicked.connect(lambda _=False, k=chapter.key: self.tutorial_requested.emit(k))
            grid.addWidget(button, 1 + i // 3, i % 3)
            self.tutorial_buttons[chapter.key] = button
        outer.addWidget(card)
        layout = QHBoxLayout()
        layout.setSpacing(18)
        outer.addLayout(layout, 1)
        side = QVBoxLayout()
        self.search = QLineEdit(placeholderText="Chercher dans le guide…")
        self.search.textChanged.connect(self._filter)
        self.topics = QListWidget()
        self.topics.addItems([title for title, _ in SECTIONS])
        self.topics.currentRowChanged.connect(self._show)
        self.search.setFixedWidth(240)
        self.topics.setFixedWidth(240)
        side.addWidget(self.search)
        side.addWidget(self.topics, 1)
        layout.addLayout(side)
        self.text = QTextBrowser()
        self.text.document().setDefaultStyleSheet(
            "h2 { color: #E8541F; } h3 { margin-top: 18px; } li { margin-bottom: 8px; } p { line-height: 140%; }")
        layout.addWidget(self.text, 1)

    def refresh(self, hotkeys: dict, done: list = ()) -> None:
        for chapter in CHAPTERS:
            mark = "✓  " if chapter.key in done else "▶  "
            self.tutorial_buttons[chapter.key].setText(mark + chapter.title)
        self.keys = {name: describe(binding) for name, binding in hotkeys.items()}
        row = max(0, self.topics.currentRow())
        self.topics.setCurrentRow(row)
        self._show(row)

    def page(self, row: int) -> str:
        title, body = SECTIONS[row]
        return f"<h2>{title}</h2>{body.format(**self.keys)}"

    def _show(self, row: int) -> None:
        if row >= 0 and self.keys:
            self.text.setHtml(self.page(row))

    def _filter(self, needle: str) -> None:
        needle = needle.lower().strip()
        first = None
        for row, (title, body) in enumerate(SECTIONS):
            hidden = bool(needle) and needle not in f"{title} {body}".lower()
            self.topics.item(row).setHidden(hidden)
            if first is None and not hidden:
                first = row
        current = self.topics.currentRow()
        if first is not None and (current < 0 or self.topics.item(current).isHidden()):
            self.topics.setCurrentRow(first)
