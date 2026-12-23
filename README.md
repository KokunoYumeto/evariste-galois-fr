# Évariste Galois, *Œuvres mathématiques* (1897) et *Manuscrits* (1908) : texte français et traduction anglaise

Les œuvres de Galois dans les deux volumes où elles ont été réunies, dans une édition produite par IA : le texte français et une traduction anglaise dans un même lecteur, reliés page par page.

**Lecteur français et anglais, 23 décembre 2026 :** [PDF](reader_french_english/Galois_Oeuvres_1897_Manuscrits_1908_French_English_Reader.pdf) (165 pages) · [sources LaTeX](reader_french_english/source/)

- ***Œuvres mathématiques***, publiées par la Société mathématique de France (Paris, Gauthier-Villars, 1897), avec une introduction d'Émile Picard : les cinq articles publiés par Galois, la lettre à Auguste Chevalier, le mémoire sur les conditions de résolubilité des équations par radicaux et le fragment sur les équations primitives.
- ***Manuscrits de Évariste Galois***, publiés par Jules Tannery (Paris, Gauthier-Villars, 1908) : une description des manuscrits, avec des corrections au premier volume ; les préfaces et les pensées que Galois écrivit en prison ; et ses essais inédits sur les groupes, les équations, les fonctions elliptiques, les équations différentielles linéaires et les surfaces du second degré.

La table, les numéros de page des imprimés dans la marge et les lettres en tête de chaque page relient les deux langues, et les renvois de Tannery au volume de 1897 mènent à ses pages. L'appendice, en anglais, donne un glossaire français-anglais de 68 termes avec ses sources, un guide des notations et la liste des 50 fautes des deux imprimés.

- Le texte français garde l'orthographe, les notations et les fautes des imprimés. Un petit cercle signale une faute et renvoie à la liste.
- Les deux langues ont été relues en entier, le français sur les imprimés et l'anglais sur le français ([compte rendu de la relecture](https://github.com/KokunoYumeto/evariste-galois-en/blob/main/proofreading/README.md), en anglais).
- Ce qui n'a été imprimé qu'après 1908 n'y figure pas, surtout les feuilles de calculs et la première partie de la préface écrite en prison. On le trouve dans *Écrits et mémoires mathématiques d'Évariste Galois*, édités par R. Bourgne et J.-P. Azra (Paris, 1962).

## Notes critiques

Les [notes critiques](https://github.com/KokunoYumeto/evariste-galois-en/blob/main/critical_notes/Galois_Critical_Notes.pdf) (12 pages, en anglais) indiquent où un énoncé ou une démonstration de Galois demande une condition ou une étape qui n'est pas imprimée, et ce qui en résulte. Elles sont rédigées par IA et ne font pas partie du lecteur. Elles remplacent les notes d'août 2026. Certaines de celles-ci étaient fausses ; la dernière section dit lesquelles.

## Fichiers antérieurs

Le [lecteur du 22 décembre 2026](reader_french_english/Galois_Oeuvres_1897_French_English_Reader.pdf) ne contient que le volume de 1897, avec une traduction plus ancienne. Le lecteur d'août 2026 reste dans [reader](reader), avec ses sources et ses pièces dans [source](source), [build](build) et [evidence](evidence). **Le texte du nouveau lecteur les remplace.**

## Réalisation

**Français, 1897.** OpenAI Codex, avec reasoning effort ultra, a transcrit le volume d'après les numérisations en août 2026. **Une grande partie du LaTeX a été reprise de l'[édition du Projet Gutenberg](https://www.gutenberg.org/ebooks/40213) (2012), réalisée par Andrew D. Hwang, K. F. Greiner, Paul Murray et l'équipe Online Distributed Proofreading Team** : la plus grande partie de l'article sur les fractions continues et du fragment sur les équations primitives, et des passages des autres articles. Le 22 décembre 2026, Claude Opus 5.6 (Anthropic) avec effort max a comparé tout le texte avec l'imprimé et l'a corrigé.

**Français, 1908.** Claude Opus 5.6 et Claude Sonnet 5.6, tous deux avec effort low, ont lu le journal et le livre le 23 décembre 2026. Claude Opus 5.6 avec effort max a comparé les deux lectures, décidé les différences sur les photographies et composé le texte.

**Anglais.** OpenAI GPT-6.2 Sol avec reasoning effort max a traduit les deux volumes le 23 décembre 2026 ; les titres des articles viennent de la traduction que GPT-5.6 Sol avec reasoning effort ultra avait faite en août. Claude Opus 5.6 a comparé la traduction avec le français (deux lectures avec effort high), puis l'a relue en entier et corrigée avec effort max.

**Appendice, lecteur et notes.** Claude Opus 5.6 avec effort max a établi le glossaire, le guide des notations et les listes de fautes, et composé le lecteur. OpenAI GPT-5.6 Sol en mode Pro a rédigé la première version des notes critiques sur le volume de 1897 ; Claude Opus 5.6 avec effort max les a vérifiées et récrites, et a rédigé celles sur le volume de 1908.

Floris Alderliefste a coordonné l'édition. Il peut rester des erreurs. Les corrections sont les bienvenues sur la [page des issues](https://github.com/KokunoYumeto/evariste-galois-fr/issues).

## Sources

- Le volume de 1897 : la numérisation d'un exemplaire par Google, [uvresmathmatiqu00frangoog](https://archive.org/details/uvresmathmatiqu00frangoog), et celle de l'exemplaire de l'Institut de mathématiques de l'Académie polonaise des sciences, dans le [dépôt numérique RCIN](https://rcin.org.pl/Content/71219/PDF/WA35_13871_5162_Aeuvres.pdf), d'où vient le portrait.
- Le volume de 1908 : l'exemplaire de l'Université du Michigan, [aan9280.0001.001.umich.edu](https://archive.org/details/aan9280.0001.001.umich.edu). Son texte a d'abord paru dans le *Bulletin des Sciences mathématiques*, 2e série, [tome XXX](https://archive.org/details/s2bulletindessci30fran) (1906), p. 226-248 et 255-263, et [tome XXXI](https://archive.org/details/s2bulletindessci31fran) (1907), p. 275-308.
- L'édition de 1846 : *Journal de Mathématiques pures et appliquées*, tome XI, p. 381-444, par Joseph Liouville.
- La première impression de l'article sur les fractions continues : [*Annales de Mathématiques* XIX](http://www.numdam.org/item/AMPA_1828-1829__19__294_0/), p. 294-301.

## Construire le lecteur

Lancer `pdflatex main.tex` dans `reader_french_english/source/` jusqu'à ce que les renvois soient stables (trois passages).

## Droits

Évariste Galois est mort en 1832, Auguste Chevalier en 1868, Joseph Liouville en 1882, Jules Tannery en 1910 et Émile Picard en 1941 ; les volumes ont paru en 1897 et en 1908. Ils sont dans le domaine public dans l'Union européenne et aux États-Unis. Le projet dédie ses droits sur la transcription, la traduction, les notes et la composition produites par IA au domaine public sous [CC0 1.0](LICENSE). Les numérisations, notices de catalogue et autres pièces de tiers dans [evidence](evidence) gardent leur propre statut.

---

[Soutenir ce travail](https://github.com/sponsors/KokunoYumeto)
