# Golfight 🏌️‍♂️
## Nom du Projet : Golfight

C'est un jeu de mini-golf 2D en vue du dessus, en 1 contre 1. Sa particularité est le placement inversé : chaque joueur choisit où son adversaire commence et où se trouve le trou de son adversaire. 
Il faut donc piéger l'autre tout en se sortant du piège qu'il nous a tendu.

---
## Vidéo démo

- [Voir la vidéo démo du projet](https://streamable.com/l5h8t6?src=player-page-share)

---
## Lancer en local (Docker)

Prérequis : Docker

```bash
git clone https://github.com/Hitghul/golfight.git
cd golfight
docker compose up -d --build
```

Ouvrir http://localhost:8080 et créer un compte
Pour jouer au mode online sur le même pc, ouvrez une fenêtre normale et une fenêtre de navigation privée

Arrêter : `docker compose down`

---

## Comptes par défaut
admin / projetinfo1A

---

## Tester le projet

1. **Connexion** : ouvrir http://localhost:8080, créer un compte (« Sign up ») ou se connecter avec `admin / projetinfo1A`.
2. **Solo** : cliquer sur le terrain, tirer la souris vers l'arrière puis relâcher. En haut à gauche s'affichent le pseudo, le nombre de coups, la vitesse de la balle et si le tir est possible. Le sable ralentit la balle. Dans l'eau, la balle revient à l'endroit d'où elle a été tirée et compte un coup de plus. Quand la balle est dans le trou, une nouvelle carte se charge.
3. **1 Vs 1 local** (deux joueurs sur le même écran) :
   - Placement inversé : le joueur 1 place la balle puis le trou du joueur 2, puis le joueur 2 fait de même pour le joueur 1.
   - Avant chaque tir, l'adversaire pose un mur (deux clics, 75 px maximum) ou clique sur « Skip ». Un tour sur deux, il retire un mur au lieu d'en poser un.
   - Le premier qui met sa balle dans son trou gagne la manche. Chacun vote ensuite « Replay » ou « Quit ».
4. **En ligne** : ouvrir une fenêtre normale et une fenêtre de navigation privée, connectées avec deux comptes différents. Cliquer sur « Online », inviter l'autre joueur, accepter, choisir une carte, puis cliquer sur « Ready » des deux côtés. La partie se joue comme en 1 Vs 1 local, chacun sur son écran.
   - Déconnexion : recharger la page d'un joueur, la partie reprend. Fermer son onglet : l'autre voit « Waiting for the opponent... » et gagne la manche par forfait au bout de 30 s.
5. **Admin** : http://localhost:8080/admin/ avec `admin / projetinfo1A`. Après une partie en ligne, Sessions, Participations et Rounds montrent les joueurs, chaque manche, la carte, le gagnant et le nombre de coups.
6. **Page 404** : ouvrir http://localhost:8080/page-inexistante.

---
## Roadmap

Priorités : **Doit** (MVP) · **Devrait** (important) · **Bonus** (si le temps le permet).

### Ce qui marche déjà

**Jeu et physique**
- [x] F1 Tir par cliquer-glisser, avec flèche de visée
- [x] F2 Physique : trajectoire droite, ralentissement, arrêt net, rebonds
- [x] F3 Chargement d'une carte depuis un fichier JSON
- [x] F4 Détection de la balle dans le trou
- [x] F5 Indicateur de vitesse de la balle et seuil de vitesse avant de pouvoir tirer
- [x] F6 Collision entre les deux balles
- [x] F7 Mode solo
- [x] F8 Phase de piégeage : poser un mur avant le tir adverse, ou en retirer un un tour sur deux
- [x] Mode 1 contre 1 en local, sur le même écran

**Multijoueur et lobby**
- [x] F10 Compte joueur : inscription et connexion avec un pseudo
- [x] F11 Liste en temps réel des joueurs connectés et disponibles
- [x] F12 Invitation d'un joueur, avec acceptation ou refus
- [x] F13 Salle commune : choix de la carte et bouton « Prêt »
- [x] F15 Synchronisation en temps réel de la partie (le serveur fait autorité)
- [x] F17 Phase de placement inversé : balle et trou de l'adversaire
- [x] F18 Fin de manche, vote « Rejouer / Quitter », score de la session
- [x] F19 Gestion des déconnexions : un joueur déconnecté a 30 s pour revenir, sinon il perd la manche par forfait
- [x] Parties en ligne enregistrées en base (sessions, manches, coups, gagnant), consultables dans l'admin

**Cartes**
- [x] F20 4 cartes au choix : carré, triangle, octogone, obstacles
- [x] F21 Obstacles variés : sable, eau, murs posés par les joueurs

**Graphisme et interface**
- [x] F30 Menu principal dans le navigateur : Solo, 1 Vs 1 local, Online
- [x] F31 Interface en jeu : pseudos, score, nombre de coups, tir possible ou non, à qui de jouer

**Déploiement**
- [x] Lancement avec Docker : PostgreSQL, Django (daphne) et Caddy sur le port 8080

### Ce qui reste à faire

- [ ] F14 Chercher ou rejoindre une salle ouverte, sans invitation (Bonus)
- [ ] F16 Tir simultané (Devrait) : abandonné, le jeu est passé au tour par tour (issue #5)
- [ ] F22 Éditeur de cartes : poser murs et obstacles, puis sauvegarder en JSON (Bonus)
- [ ] F30 Page « Réglages » dans le menu (Doit)
- [ ] F32 Chargement et application de textures (Devrait)
- [ ] F33 Particules (Bonus)
- [ ] F34 Animation de transition entre les écrans (Bonus)
- [ ] F35 Effets sonores (Bonus)
- [ ] Tests automatisés et intégration continue (GitHub Actions)

---

## Suivi du projet

- Cahier de labo : les [issues GitHub](https://github.com/Hitghul/golfight/issues?q=is%3Aissue). Le début du projet (septembre – octobre) est aussi dans [cahier_de_labo.txt](cahier_de_labo.txt).
- Tableau de suivi : `Golfight - Suivi de projet08102026.xlsx`.

---

## Modèle de données
![graphe des modèles](docs/models.png)
