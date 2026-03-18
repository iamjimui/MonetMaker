# Step 5: Paulychrome Gauguin
## Dépendances

Similaires à l'étape 4

## Approche
### Flow

Pour cette dernière étape nous avons réécrit la majorité du code, et ajouté une classe intermédiaire pour représenter une image et ses différentes couches.
Le programme va commencer par blur l'image, puie extraire ses canny edges, et enfin extraire ses différentes couleurs sous forme de couches.
Ensuite le programme va simplement afficher l'image couche par couche via un KDTree.

### Algorithmie

Le programme récupère l'image à afficher en ligne de commande, et avant d'appliquer le canny edges, l'image est blur selon l'algorithme choisi par l'utilisateur.
Une fois l'image blur et les canny edges extraits, un algorithme de clustering va extraire les couleurs de l'image en n différentes couches (5 par défaut).
Pour l'affichage c'est un KDTree qui se charge de choisir quels pixels colorier.


/!\ L'affichage complet de l'image en couleur mets entre 3m30 et 4m10 pour l'image du lion /!\

Ligne de commande: -i ./resources/lion.jpg
