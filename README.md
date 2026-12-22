# Évariste Galois, *Œuvres mathématiques* (1897) : texte français et traduction anglaise

Le volume publié en 1897 par la Société mathématique de France (Paris, Gauthier-Villars, avec une introduction d'Émile Picard), complet, dans une édition produite par IA : le texte français et une traduction anglaise dans un même lecteur, reliés page par page.

**Lecteur français et anglais, 22 décembre 2026 :** [PDF](reader_french_english/Galois_Oeuvres_1897_French_English_Reader.pdf) (85 pages) · [sources LaTeX](reader_french_english/source/)

Il contient l'introduction de Picard, les cinq articles publiés par Galois, la lettre à Auguste Chevalier, le mémoire sur les conditions de résolubilité des équations par radicaux et le fragment sur les équations primitives. La table, les numéros de page de l'imprimé dans la marge et les lettres en tête de chaque page relient les deux textes. L'appendice, en anglais, donne un glossaire français-anglais avec ses sources, un guide des notations et la liste des 23 fautes de l'imprimé.

- Le texte français garde l'orthographe, les notations et les fautes de l'imprimé. Un petit cercle signale une faute et renvoie à la liste.
- Le texte français a été relu en entier sur l'imprimé, et la traduction en entier sur le français ([compte rendu de la relecture](https://github.com/KokunoYumeto/evariste-galois-en/blob/main/proofreading/README.md), en anglais).
- Les autres manuscrits de Galois, publiés par Jules Tannery en 1908, n'y figurent pas.

## Notes critiques

Les [notes critiques](https://github.com/KokunoYumeto/evariste-galois-en/blob/main/critical_notes/Galois_1897_Critical_Notes.pdf) (6 pages, en anglais) indiquent où un énoncé ou une démonstration de Galois demande une condition ou une étape qui n'est pas imprimée, et ce qui en résulte. Elles sont rédigées par IA et ne font pas partie du lecteur. Elles remplacent les notes d'août 2026. Certaines de celles-ci étaient fausses ; la dernière section des nouvelles notes dit lesquelles.

## Fichiers antérieurs

Le lecteur d'août 2026 reste dans [reader](reader), avec ses sources et ses pièces dans [source](source), [build](build) et [evidence](evidence). **Le texte du nouveau lecteur le remplace** ; l'ancien n'a pas les corrections du 22 décembre 2026.

## Réalisation

OpenAI Codex, avec reasoning effort ultra, a transcrit le volume d'après les numérisations en août 2026. **Une grande partie du LaTeX a été reprise de l'[édition du Projet Gutenberg](https://www.gutenberg.org/ebooks/40213) (2012), réalisée par Andrew D. Hwang, K. F. Greiner, Paul Murray et l'équipe Online Distributed Proofreading Team** : la plus grande partie de l'article sur les fractions continues et du fragment sur les équations primitives, et des passages des autres articles. Jusqu'au 22 décembre 2026, ce dépôt ne le disait pas.

OpenAI GPT-5.6 Sol avec reasoning effort ultra a traduit le texte en anglais en août 2026 ; en mode Pro, il a rédigé la première version des notes critiques. Floris Alderliefste a coordonné l'édition.

Le 22 décembre 2026, Claude Opus 5.6 (Anthropic) avec effort max a comparé tout le texte français avec l'imprimé, relu l'anglais en entier sur le français, corrigé les deux textes, établi le glossaire, le guide des notations et la liste des fautes, composé le lecteur, et vérifié et récrit les notes critiques.

Il peut rester des erreurs. Les corrections sont les bienvenues sur la [page des issues](https://github.com/KokunoYumeto/evariste-galois-fr/issues).

## Sources

- Le volume de 1897 : la numérisation d'un exemplaire par Google, [uvresmathmatiqu00frangoog](https://archive.org/details/uvresmathmatiqu00frangoog), et celle de l'exemplaire de l'Institut de mathématiques de l'Académie polonaise des sciences, dans le [dépôt numérique RCIN](https://rcin.org.pl/Content/71219/PDF/WA35_13871_5162_Aeuvres.pdf), d'où vient le portrait.
- L'édition de 1846 : *Journal de Mathématiques pures et appliquées*, tome XI, p. 381-444, par Joseph Liouville.
- Jules Tannery, *Manuscrits de Évariste Galois*, Paris, Gauthier-Villars, 1908.

## Construire le lecteur

Lancer `pdflatex main.tex` dans `reader_french_english/source/` jusqu'à ce que les renvois soient stables (trois passages).

## Droits

Évariste Galois est mort en 1832, Joseph Liouville en 1882 et Émile Picard en 1941, et le volume a paru en 1897. Il est dans le domaine public dans l'Union européenne et aux États-Unis. Le projet dédie ses droits sur la transcription, la traduction, les notes et la composition produites par IA au domaine public sous [CC0 1.0](LICENSE). Les numérisations, notices de catalogue et autres pièces de tiers dans [evidence](evidence) gardent leur propre statut.

---

[Soutenir ce travail](https://github.com/sponsors/KokunoYumeto)
