# Projet EDA – SCIA-G Exercice de Fouille interactive de motifs avec préférences de l’utilisateur

## 1 Contexte

Les jeux de données transactionnels et séquentiels (paniers d’achats, logs
de navigation, événements temporels) contiennent des motifs utiles pour
la recommandation, l’analyse comportementale et la détection d’anomalies.
Cependant, le nombre de motifs extraits par des algorithmes classiques (FPGrowth, Apriori, PrefixSpan) peut rapidement devenir ingérable.
Cet exercice propose une approche pratique et interactive : générer
d’abord un pool de motifs avec un seuil bas (étape 1), puis sélectionner de
façon contrôlée et expliquée un échantillon de motifs pertinents et nonredondants via une interface web (étape 2). L’accent est mis sur la reproductibilité, l’évaluation quantitative (qualité, diversité, couverture) et la capacité
d’un utilisateur final (analyste / product owner) à piloter l’exploration par
des paramètres et du feedback. Une dernière approche consiste à utiliser un
algorithme d’échantillonnage en sortie de motifs à la place d’une approche
de fouille exhaustive.
Dans ce contexte, votre solution doit être générique et accessible à distance, permettant à un utilisateur non expert d’analyser ses propres données.
Pour simplifier, on peut considérer des données transactionnelles pondérées
ou non, numériques et/ou catégorielles.

## 2 Objectifs

Vous devez concevoir, implémenter et évaluer un pipeline complet comprenant :

### 1. Extraction (Étape 1 — pool de candidats)
- Implémenter/adapter un algorithme de fouille exhaustive de données pour produire un pool P de motifs avec un seuil bas ; fournir
pré-traitement et binarisation/agrégation.
- Calculer pour chaque motif des métriques standard : support,
confidence, lift, couverture, longueur.
### 2. Échantillonnage interactif (Étape 2)
- Définir au moins une stratégie de scoring composite (ex. combinaison normalisée de support, lift, surprise, pénalité de redondance).
- Implémenter un algorithme d’échantillonnage pondéré (importance
sampling ou MCMC léger) paramétrable par l’utilisateur (taille k,
remise/non-remise, ...).
- Intégrer un mécanisme simple de feedback utilisateur (like/dislike)
qui ré-pondère les motifs et permet une boucle interactive.
### 3. Application interactive & UX
- Développer une application Streamlit ou Dash pour : upload de
données, réglages en temps réel, affichage tableau/graph/heatmap,
export CSV, boutons de feedback.
- Optimiser la latence pour assurer une expérience interactive raisonnable (objectif < 2–3 secondes pour rafraîchissement sur laptop).
### 4. Évaluation & reproductibilité
Mettre en place métriques d’évaluation : taux d’acceptation (via feedback), diversité, coverage, stabilité (sensibilité à seed), et temps de
réponse.
### 5. Échantillonnage en sortie de motifs
Remplacez l’algorithme d’extraction exhaustive de motifs par un algorithme d’échantillonnage en sortie de votre choix. Cette solution permettra à votre solution de mieux s’adapter aux grosses bases de données
de l’utilisateur. Dans ce cas, il faudra aussi afficher la distribution des
motifs dans l’échantillon en sortie suivant la mesure d’intérêt choisie
par l’utilisateur

## 3 Rendu
Le rendu attendu comprend :
### 1. Un rapport synthétique (4 à 6 pages maximum hors annexe) décrivant :
- la démarche suivie ;
- les choix techniques et méthodologiques (algorithmes, paramètres,
métriques) ;
- les résultats obtenus (visualisations, mesures de qualité/diversité) ;
- une discussion critique (interprétation, limites, pistes d’amélioration).
### 2. Une interface web fonctionnelle permettant :
- de charger un jeu de données transactionnel ou séquentiel ;
- de visualiser les motifs extraits et leurs caractéristiques ;
- de filtrer, trier ou échantillonner les motifs ;
- d’évaluer la qualité et la couverture du sous-ensemble sélectionné.
### 3. Un code reproductible, documenté et exécutable, fourni sous forme
d’un dépôt Git (GitHub, GitLab, etc.) ou d’une archive.
- Le code doit permettre de rejouer les expériences à partir d’un jeu
de données d’exemple.
- L’usage d’un environnement virtuel ou d’un fichier requirements.txt
est recommandé

