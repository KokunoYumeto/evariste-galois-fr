# Évariste Galois, *Œuvres mathématiques* (1897) : transcription diplomatique et notes critiques

Une transcription diplomatique en LaTeX des *Œuvres mathématiques* d'Évariste Galois dans l'édition de 1897 (Paris,
Gauthier-Villars, avec une introduction d'Émile Picard), complète : pages de titre et portraits, introduction,
mémoires, notes, lettre à Auguste Chevalier et fragment « Des équations primitives qui sont solubles par radicaux ». Elle est accompagnée de notes critiques qui expliquent les erreurs du
texte imprimé, complètent des démonstrations et comparent d'autres témoins.

## Réalisation

La transcription et l'édition sont produites par IA (OpenAI Codex, reasoning effort ultra) d'après l'exemplaire numérisé de l'Internet Archive
(`uvresmathmatiqu00frangoog`) ; le texte diplomatique reproduit l'édition de 1897 sans corrections silencieuses. Les
notes critiques sont séparées : la recherche critique et le dossier documentaire sont d'OpenAI GPT-5.6 Sol en mode Pro ;
l'intégration dans les lecteurs français et anglais et le contrôle qualité sont d'OpenAI GPT-5.6 Sol avec reasoning effort ultra. Les
78 pages diplomatiques du lecteur ont été comparées avec la version contrôlée précédente (flux de contenu, texte
extrait, boîtes de page et rendu pixel par pixel).

## État

Les [mentions du portrait et la devise de l’éditeur](evidence/PORTRAIT_ET_DEVISE.md) se lisent grâce à deux autres exemplaires de 1897. L’origine de la seconde image du portrait, à la vue 21, demeure incertaine. Les deux vues sont conservées.

## Traduction anglaise

[evariste-galois-en](https://github.com/KokunoYumeto/evariste-galois-en) : traduction anglaise de la même édition,
avec les mêmes notes critiques.

## Contenu

- [Lecteur PDF](reader/00_GALOIS_1897_FR_CURRENT_LINKED_READER.pdf) : quatre pages de présentation, la transcription
  diplomatique de 78 pages, puis les notes critiques.
- [source/diplomatic](source/diplomatic/README.md) : les sources LaTeX de la transcription, page par page, avec les
  figures.
- [source/critical](source/critical) : le relevé des erreurs de l'imprimé et des points non résolus, les variantes des
  témoins et le rapport critique.
- [evidence](evidence) : l'identité des sources, la couverture par pièce
  ([COMPONENT_COVERAGE.tsv](evidence/COMPONENT_COVERAGE.tsv)) et les contrôles du lecteur.
- [build](build) et [BUILD_INSTRUCTIONS.md](BUILD_INSTRUCTIONS.md) : la construction reproductible du lecteur
  (Python 3 avec `reportlab`, `pypdf` et `Pillow`, et `pdftoppm`).

## Sources

- Évariste Galois, *Œuvres mathématiques*, publiées sous les auspices de la Société mathématique de France, avec une
  introduction d'Émile Picard, Paris, Gauthier-Villars, 1897. Exemplaire numérisé :
  [Internet Archive](https://archive.org/details/uvresmathmatiqu00frangoog) ; les autres témoins sont identifiés dans
  [evidence/SOURCE_AUTHORITY.json](evidence/SOURCE_AUTHORITY.json).

## Droits

L'œuvre de 1897 est dans le domaine public. Dans la mesure où le projet détient des droits sur la composition
moderne, l'apparat critique, les métadonnées, les scripts et les pièces justificatives, ils sont dédiés au domaine
public sous [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/deed.fr) ; les numérisations et notices de
catalogue de tiers gardent leur propre statut. Voir [LICENSE](LICENSE).
