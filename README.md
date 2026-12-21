# Laseroscope
## Le meilleur jeu de lasers avec plein de mécaniques intéressantes !
[![Python](https://img.shields.io/badge/python-%233670A0.svg?style=for-the-badge&logo=python&logoColor=ffdd54)](https://www.python.org/downloads/release/python-3150/) [![PyPI Version](https://img.shields.io/pypi/v/pygame-ce?style=for-the-badge&label=pygame-ce)](https://pyga.me) [![Discord](https://img.shields.io/badge/Discord-%235865F2.svg?style=for-the-badge&logo=discord&logoColor=white)](https://discord.gg/qg3JYXRdvQ)
---

> [!TIP]
> __Python 3.15__ est recommandé avec __Pygame-ce__. __Pypresence__ est optionnel :).
---

### Formules :
#### Voici de nombreuses formules tirées de divers endroits mentionnés dans nos sources :
- __Loi de Sneil-Descartes sur la réflexion :__ $$\theta_1 = \theta_r$$
- __Loi de Sneil-Descartes sur la réfraction :__ $$n_1 \times sin(\theta_1) = n_2 \times sin(\theta_2) $$
- __Angle limite :__ $$\theta_l = arcsin \left(\frac{n_2}{n_1}\right)$$
- __Loi de Cauchy simplifiée sur l'optique :__ $$n = A + \frac{B}{\lambda ^ 2}$$
- __Coefficients de Fresnel :__ $$r_s = \frac{n_1 \times cos(\theta_1) - n_2 \times cos(\theta_2)} {n_1 \times cos(\theta_1) + n_2 \times cos(\theta_2)}$$ et $$r_p = \frac {n_2 \times cos(\theta_1) - n_1 \times cos(\theta_2)} {n_2 \times cos(\theta_1) + n_1 \times cos(\theta_2)}$$ et $$R = \frac{{r_s} ^ 2 + {r_p} ^ 2}{2}$$
- __Calcul des intensités :__ $$I_r = R \times I_i$$ et $$I_t = I_i - I_r$$

---
### Mécanisme de rendu

```mermaid
flowchart LR
A[Chemin relatif de l'image] -->|Fonction to_absolute_path| B[Chemin absolu de l'image]
    B --> |Chargement de l'image| C[Image brute]
    C --> |Méthode de Screen| D[Surface tournée et redimensionnée à partir de la taille de l'écran]
    D --> |Méthode draw| E[Affichage]
```

---
### Pourquoi ce jeu est-il super ?
#### Ceci n'est fondé que sur notre point de vue erroné et totalement arbitraire

| Fonctionnalité                                    | Laseroscope | Autres jeux |
|:--------------------------------------------------|:-----------:|:-----------:|
| Éditeur                                           | ✔️         | ❌          |
| Sauvegarde niveaux                                | ✔️         | ❌          |
| Sauvegarde paramètres                             | ✔️         | ❌          |
| Optimisations de rendu                            | ✔️         | ❌          |
| Manière ludique d'apprendre l'optique géométrique | ✔️         | ❌          |
| Très peu de modules (seul pygame est obligatoire) | ✔️         | ❌          |
| Très beau README _x)_                             | ✔️         | ❌          |
| Nom de jeu et logo très qualitatifs               | ✔️         | ❌          |
| Le créateur n'a même pas pris spé Physique ;-;    | ✔️         | ❌          |
| On a été 2<sup>èmes</sup> au concours Alkindi 2026| ✔️         | ❌          |

---
### Sources :

> [!WARNING]
> **SEULE LA FONCTION "barycentric formula" EST UN MORCEAU DE CODE PRÉLEVÉ SUR INTERNET**
> ###### Source: https://www.geeksforgeeks.org/dsa/check-whether-a-given-point-lies-inside-a-triangle-or-not 
> Le code a été fait **SANS IA** bien-sûr :D

#### De nombreuses recherches, surtout mathématiques et de physique, ont été effectuées pour réaliser ce projet :
 - [Formule pour obtenir les coins d'un rectangle penché](src/objects/schéma%20de%20la%20mort.png)
 - Loi de Sneil-Descartes sur la réflexion et réfraction : cours de physique-chimie:
 - [Loi de Cauchy sur l'optique](https://fr.wikipedia.org/wiki/Loi_de_Cauchy_(optique))
 - [Coefficients de Fresnel](https://fr.wikipedia.org/wiki/Coefficients_de_Fresnel)
 - [Angle limite (rélexion totale)](https://fr.wikipedia.org/wiki/R%C3%A9flexion_totale)

#### D'autres ont été faites via la documentation de modules:
 - [Pygame](https://www.pygame.org/docs/)
 - [Pygame-ce](https://pyga.me/docs/)

#### Enfin, pour certaines parties strictement mathématiques telles que les équations de cercle, l'IA a aidé sur certains points, comme lors de la résolution d'équations.
