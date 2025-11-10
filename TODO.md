# TODO

## Frontend

[] chargement du dataset utilisateur (transactionnel) et envoi au back pour préprocessing
[] le back retourne le dataset préprocesser => l'afficher avec préprocessing et binarisation/agrégation
[] l'utilisateur va ensuite effectuer une fouille exhaustive sur le dataset: il peut choisir l'algo parmis ceux proposés (ceux implémentés), choisir le seuil (par défaut bas) et lancer la fouille
[] une fois la fouille effectuée, le back envoie la liste des patterns au front => afficher la liste des motifs avec le support, la confidence, le lift, la couverture et la longueur associée
[] l'utilisateur peut ensuite choisir une stratégie de scoring composite parmis celles implémentées (afficher avantages/inconvénients de chacunes)
[] l'utilisateur peut ensuite lancer l'échantillonage en choisissant l'algo et les paramètres
[] une fois l'échantillonage finit, le back renvoie l'échantillon de patterns, le front l'affiche
[] l'utilisateur peut alors liker ou disliker l'échantillon :
    - si like: ne rien faire et l'utilisateur peut télécharger l'échantillon
    - si dislike: refaire un échantillonage

## Backend

[X] implémenter des algorithmes de pattern mining pour produire un pool P de patterns (avec seuil bas volontaire)
[X] calculer pour chaque pattern : support, confidence, lift, couverture, longueur
[X] définir au moins une stratégie de scoring composite (combinaison normalisée de support, lift, surprise, pénalité de redondance)
[] implémenter un algorithme d'échantillonage pondéré (importance sampling ou MCMC léger) paramétrable par l'utilisateur (taille k, remise/non-remise...)
[] intégrer un mécanisme de feedback utilisateur (like/dislike) qui ré-pondère les motifs et permet une boucle interactive
[] mettre en place des métriques de performance (taux d'acceptation, diversité, coverage, stabilité avec seed, temps de réponse...)
[] remplacer l'algo d'extraction exhaustive de motifs par un algo d'échantillonage en sortie (algo à définir). Le but est de mieux s'adapter aux grosses databases
[] afficher la distribution des motifs dans l'échantillon en sortie suivant la mesure d'intérêt choisie par l'utilisateur
