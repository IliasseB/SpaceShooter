# 🚀 Space Shooter - Chef d'œuvre Multimédia

**Space Shooter** est un jeu de tir spatial à défilement vertical que j'ai pu développer en Python. Le joueur y incarne le pilote d'un vaisseau spatial dont l'objectif est de survivre le plus longtemps possible au sein d'un champ d'astéroïdes infini. Le but est de tenir le plus longtemps possible et de récolter des ressources pour améliorer ton vaisseau.

<div align="center">
  <img src="assets/screenshot_gameplay.jpg" alt="Capture du Gameplay" />
  <p><b>Figure 1 : Aperçu du gameplay</b></p>
</div>

---

## 🎮 Fonctionnalités

Le jeu propose une véritable progression grâce à des mécaniques spécifiques :

* **Système de Surchauffe :** L'arme du vaisseau est soumise à un système de surchauffe: une jauge de chaleur se remplit au fur et à mesure de tirer. Si elle atteint son maximum, l'arme se bloque pendant 5 secondes, laissant le joueur vulnérable.
* **Météorites Rouges (Danger) :** Une mécanique de "Danger" faisant apparaître à partir du niveau 2: des météorites rouges. Si l'une des météorites rouges est détruite avant de dépasser la moitié du terrain vous gagnez plus de points, mais sinon, vous perdez instantanément.
* **Boutique Intégrée :** Une boutique intégrée qui te permettra de dépenser l'or gagné lors de tes dernières parties afin de débloquer et d'équiper deux nouveaux vaisseaux.
* **Sauvegardes :** Vos scores, votre or et l'état de votre flotte sont sauvegardés dans des fichiers textes locaux (`save.txt`, `or.txt`, `record.txt`).

---

## 🚢 Flotte de Vaisseaux

Trois vaisseaux totalement différents avec un gameplay unique sont disponibles:

| Vaisseau | Description | Statistiques Spéciales |
| :--- | :--- | :--- |
| **Nebula** | Le vaisseau de base qui ne possède pas de statistique particulières. | Équilibré. |
| **Aegis** | Un vaisseau plus lent mais qui est capable de survivre après avoir touché une météorite. | **2 Points de Vie**. |
| **Hyperion** | Un vaisseau avec une plus grande cadence de tir et une capacité de surchauffe moindre. | **Cadence de tir élevée**. |

<div align="center">
  <img src="assets/screenshot_shop.jpg" alt="La Boutique" />
  <p><b>Figure 2 : Interface de la boutique</b></p>
</div>

---

## 🛠️ Détails Techniques

### Architecture du Projet
Le projet adopte une architecture modulaire pour séparer la logique de jeu de l'interface utilisateur:
* **`main.py` :** Pilote la boucle principale, la gestion des menus et le système de sauvegarde.
* **`controle.py` :** Contient les classes (Joueur, Ennemi, Balle) et la logique physique.
* **`constantes.py` :** Centralise les paramètres globaux (couleurs, dimensions, FPS).

### Technologies utilisées

* **Langage :** Python.
* **Bibliothèque :** Pygame (Graphismes et événements).
* **Collisions de précision :** Utilisation de `pygame.mask` pour gérer les collisions au pixel près, évitant les erreurs dues aux zones transparentes des images.
* **Programmation Orientée Objet (POO) :** Utilisation intensive de `pygame.sprite.Sprite` pour la gestion des entités dynamiques.


---

## ⌨️ Commandes de vols :

* **Flèches directionnelles :** Déplacer le vaisseau.
* **Espace :** Tirer.
* **Échap :** Pause.
* **R :** Rejouer (après un Game Over).
* **Q :** Retour au menu (après un Game Over).

---

## 🚀 Installation et Lancement

Fichiers nécessaires à la racine :
- `main.py` : version Pygame à lancer.
- `requirements.txt` : liste des dépendances (Pygame).

```powershell
# 1. Créer et activer l'environnement virtuel (Windows PowerShell)
python -m venv mon_env
& .\mon_env\Scripts\activate

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Lancer le jeu
python main.py
```

