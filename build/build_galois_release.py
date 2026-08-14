from __future__ import annotations

import csv
import html
import os
import re
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.annotations import Link
from pypdf.generic import NameObject, TextStringObject
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
)


ROOT = Path(__file__).resolve().parents[1]
EXACT_DOI = "10.5281/zenodo.21925876"
CONCEPT_DOI = "10.5281/zenodo.21923856"
VERSION = '2026-08-14 r2'

DIPLOMATIC_PDF = (
    ROOT
    / "source"
    / "diplomatic"
    / "GAL1897_1897_SOURCE_FAITHFUL_CANDIDATE_P13R_AUDIT_BUILD.pdf"
)
POST_P13_DIR = ROOT / "evidence" / "post_p13" / "r2_authority" / "ledgers"
ERRATA_CSV = POST_P13_DIR / "CRITICAL_ERRATA_CATALOGUE.csv"
TASKS_CSV = POST_P13_DIR / "MASTER_21_TASK_LEDGER.csv"
OPEN_CSV = POST_P13_DIR / "OPEN_AFTER_21_TASKS.csv"
PRIOR_NOTICE_CSV = POST_P13_DIR / "BIBLIOGRAPHIC_PRIOR_NOTICE_MATRIX.csv"

BUILD_DIR = ROOT / "work_build"
FRONT_PDF = BUILD_DIR / "front_matter.pdf"
SUPPLEMENT_PDF = BUILD_DIR / "gpt_critical_supplement.pdf"
FINAL_PDF = ROOT / "reader" / "00_GALOIS_1897_FR_CURRENT_LINKED_READER.pdf"


def register_fonts() -> None:
    system_root = os.environ.get("WINDIR") or os.environ.get("SystemRoot")
    if not system_root:
        raise RuntimeError("WINDIR or SystemRoot is required for bundled fonts")
    font_dir = Path(system_root) / "Fonts"
    pdfmetrics.registerFont(TTFont("Arial", str(font_dir / "arial.ttf")))
    pdfmetrics.registerFont(TTFont("Arial-Bold", str(font_dir / "arialbd.ttf")))
    pdfmetrics.registerFont(TTFont("TimesNewRoman", str(font_dir / "times.ttf")))
    pdfmetrics.registerFont(TTFont("TimesNewRoman-Bold", str(font_dir / "timesbd.ttf")))
    pdfmetrics.registerFont(TTFont("CourierNew", str(font_dir / "cour.ttf")))


def safe(value: object) -> str:
    text = "" if value is None else str(value)
    return html.escape(text).replace("\n", "<br/>")


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def supplement_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="SupplementTitle",
            parent=styles["Title"],
            fontName="Arial-Bold",
            fontSize=23,
            leading=28,
            textColor=colors.HexColor("#17365D"),
            alignment=TA_CENTER,
            spaceAfter=12,
        )
    )
    styles.add(
        ParagraphStyle(
            name="SupplementSubtitle",
            parent=styles["Normal"],
            fontName="Arial",
            fontSize=11.5,
            leading=16,
            textColor=colors.HexColor("#40566F"),
            alignment=TA_CENTER,
            spaceAfter=15,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Section",
            parent=styles["Heading1"],
            fontName="Arial-Bold",
            fontSize=17,
            leading=21,
            textColor=colors.HexColor("#17365D"),
            spaceBefore=8,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Record",
            parent=styles["Heading2"],
            fontName="Arial-Bold",
            fontSize=12.2,
            leading=15,
            textColor=colors.HexColor("#1E4E79"),
            keepWithNext=True,
            spaceBefore=10,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            name="BodyUnicode",
            parent=styles["BodyText"],
            fontName="TimesNewRoman",
            fontSize=9.4,
            leading=13.1,
            textColor=colors.HexColor("#202020"),
            spaceAfter=5,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Field",
            parent=styles["BodyText"],
            fontName="Arial",
            fontSize=8.5,
            leading=11.5,
            leftIndent=5 * mm,
            firstLineIndent=-5 * mm,
            spaceAfter=3,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Small",
            parent=styles["BodyText"],
            fontName="Arial",
            fontSize=8,
            leading=10.5,
            textColor=colors.HexColor("#4C4C4C"),
            spaceAfter=4,
        )
    )
    return styles


def supplement_page(canvas_obj: canvas.Canvas, doc: BaseDocTemplate) -> None:
    canvas_obj.saveState()
    width, height = A4
    canvas_obj.setStrokeColor(colors.HexColor("#C8D3DF"))
    canvas_obj.line(20 * mm, 16 * mm, width - 20 * mm, 16 * mm)
    canvas_obj.setFont("Arial", 7.5)
    canvas_obj.setFillColor(colors.HexColor("#52677D"))
    canvas_obj.drawString(20 * mm, 10 * mm, "Évariste Galois — notes critiques")
    canvas_obj.drawRightString(
        width - 20 * mm, 10 * mm, f"Notes critiques · page {doc.page} · {EXACT_DOI}"
    )
    canvas_obj.restoreState()


def validate_post_p13_inputs(
    errata: list[dict[str, str]],
    tasks: list[dict[str, str]],
    open_records: list[dict[str, str]],
    prior_notice: list[dict[str, str]],
) -> dict[str, object]:
    expected_error_ids = {
        "W02-PE001",
        "W03-PE001", "W03-PE002", "W03-PE003",
        "W04-SE001", "W04-SE002", "W04-SE003", "W04-SE004",
        "W05-SE001", "W05-SE002",
        "W06-PE001", "W06-SE001",
        "W07-SE001", "W07-SE002", "W07-SE003", "W07-SE004", "W07-SE005",
        "W08-PE001", "W08-PE002",
        "W09-PE001", "W09-PE002", "W09-SE001", "W09-SE002", "W09-SE003",
        "W09-SE004", "W09-SE005", "W09-SE006",
        "W10-PE001", "W10-PE002", "W10-PE003", "W10-PE004", "W10-PE005",
        "W10-PE006", "W10-SE001", "W10-SE002",
        "W11-PE001",
    }
    error_ids = [row.get("error_id", "") for row in errata]
    if len(errata) != 36 or set(error_ids) != expected_error_ids or len(error_ids) != len(set(error_ids)):
        raise RuntimeError("Post-P13 errata universe is not the exact frozen 36-record set")
    if any(
        row.get("critical_layer_state") != "closed"
        or row.get("diplomatic_layer_mutated") != "no"
        for row in errata
    ):
        raise RuntimeError("Every erratum must be closed without mutating the diplomatic layer")

    expected_task_ids = {
        *(f"POST-P13-A{index:03d}" for index in range(1, 15)),
        *(f"W10-DA{index:03d}" for index in range(1, 5)),
        *(f"W11-DA{index:03d}" for index in range(1, 4)),
    }
    task_ids = [row.get("task_id", "") for row in tasks]
    if len(tasks) != 21 or set(task_ids) != expected_task_ids or len(task_ids) != len(set(task_ids)):
        raise RuntimeError("Post-P13 task universe is not the exact frozen 21-task set")
    status_counts: dict[str, int] = {}
    for row in tasks:
        status = row.get("status", "")
        status_counts[status] = status_counts.get(status, 0) + 1
    expected_status = {
        "repaired": 10,
        "proved": 9,
        "rejected": 2,
    }
    if status_counts != expected_status:
        raise RuntimeError(f"Post-P13 task dispositions drifted: {status_counts!r}")

    expected_open = {"W01-U001", "W01-U002", "W01-U003"}
    open_ids = [row.get("record_id", "") for row in open_records]
    if len(open_records) != 3 or set(open_ids) != expected_open or len(open_ids) != len(set(open_ids)):
        raise RuntimeError("Open-record universe is not the exact R2 three-record W01 set")
    open_status_counts: dict[str, int] = {}
    for row in open_records:
        status = row.get("status", "")
        open_status_counts[status] = open_status_counts.get(status, 0) + 1
    if open_status_counts != {"carried_forward_unresolved_outside_21_task_scope": 3}:
        raise RuntimeError(f"Open-record disposition drifted: {open_status_counts!r}")

    prior_ids = [row.get("record_id", "") for row in prior_notice]
    if len(prior_notice) != 52 or len(prior_ids) != len(set(prior_ids)):
        raise RuntimeError("Prior-notice matrix is not the exact R2 52-record matrix")
    if not expected_error_ids.issubset(set(prior_ids)):
        raise RuntimeError("Prior-notice matrix omits one or more of the 36 errata")
    return {
        "errata": 36,
        "tasks": 21,
        "task_dispositions": status_counts,
        "open_records": 3,
        "open_record_dispositions": open_status_counts,
        "prior_notice_records": 52,
    }


FRENCH_REPAIRS = {
    "W02-PE001": "Lire « développent » : la syllabe répétée dans « déveveloppent » est une coquille.",
    "W03-PE001": "Remplacer la lettre imprimée a par p dans l’expression conjuguée : on obtient p-B.",
    "W03-PE002": "Remplacer « compris entre 0 et 1 » par l’inégalité -1 < p-B < 0.",
    "W03-PE003": "Le second résultat doit être 3-A, et non 3-1/A.",
    "W04-SE001": "Limiter le quotient aux couples (x,h) tels que f(x+h) ≠ f(x).",
    "W04-SE002": "Supprimer l’existence a priori des fonctions dérivées; supposer explicitement la différentiabilité ou l’existence de la limite du quotient.",
    "W04-SE003": "Exiger que ψ soit injective sur le domaine utile, ou choisir explicitement une branche inverse φ.",
    "W04-SE004": "Supposer la continuité sur l’intervalle fermé; conclure à au moins un extremum intérieur, et aux deux types d’extrema seulement sous la condition de signe adéquate.",
    "W05-SE001": "Remplacer la liste finie d’exceptions par le théorème affine moderne : un groupe primitif résoluble fini possède un socle élémentaire-abélien régulier et un stabilisateur irréductible; la semi-linéarité de dimension un est une restriction supplémentaire.",
    "W05-SE002": "Nuancer l’impossibilité en mentionnant les abaissements exceptionnels pour p=7 et p=11.",
    "W06-PE001": "Employer comme reconstruction critique cohérente ψ(x)=(Y/(X/x^n))^(1/n), sans prétendre qu’elle est l’unique correction historique.",
    "W06-SE001": "Pour X=Σ c_j x^j avec c_j ≥ 0, exiger au moins un coefficient c_j>0 d’indice j<n; même condition pour Y.",
    "W07-SE001": "Retirer cet exemple comme preuve d’une non-exprimabilité par radicaux; conserver seulement le constat que la formule quadratique de caractéristique zéro dégénère.",
    "W07-SE002": "Ajouter a ≠ 0 et a_1 ≠ 0 modulo p avant d’appliquer le petit théorème de Fermat.",
    "W07-SE003": "Ajouter le cas de caractéristique p : si F′=0, extraire une racine p-ième et recommencer; sinon effectuer la factorisation sans carré via pgcd(F,F′).",
    "W07-SE004": "Employer pgcd(F,x^p-x) pour inclure toutes les classes résiduelles, ou tester x=0 séparément.",
    "W07-SE005": "Pour le degré exact ν, retirer les facteurs provenant des sous-corps propres; on peut utiliser l’inversion de Möbius appliquée à x^(p^d)-x.",
    "W08-PE001": "Remplacer le second 5 par 4 : la rangée devient ∞,1,3,4,5,9.",
    "W08-PE002": "Lire « réduction » au lieu de « équation » dans la couche critique.",
    "W09-PE001": "Lire « cette fonction » au lieu de « celle fonction ».",
    "W09-PE002": "Rétablir l’accent : « propriété ».",
    "W09-SE001": "Dans K(V)[X], établir pgcd(P,Q)=X-a_i puis utiliser une identité de Bézout pour exprimer a_i rationnellement en V.",
    "W09-SE002": "Poser L/K corps de décomposition, M=K(r), E=L∩M et H=Gal(L/E); alors [G:H]=[E:K] divise [M:K]. La dichotomie 1-ou-p ne vaut que si [M:K]=p est premier.",
    "W09-SE003": "Si M/K est un corps de décomposition, E=L∩M est galoisien sur K; ainsi H=Gal(L/E) est normal dans G et les sous-groupes conjugués coïncident après adjonction de toutes les racines auxiliaires.",
    "W09-SE004": "Considérer tous les coefficients de Fourier R_m=Σ ζ^(mj)θ_j et choisir un coefficient non nul avec m≠0; ne pas privilégier R_1.",
    "W09-SE005": "Exiger que l’extension radicale soit cyclique galoisienne de degré premier dans le cadre de Kummer hérité; la réductibilité force alors la décomposition complète.",
    "W09-SE006": "Insérer la qualification « non identique » avant l’assertion sur les points fixes affines.",
    "W10-PE001": "Remplacer le second indice k_1 répété par k_2.",
    "W10-PE002": "Lire ψ(k_2), et non ψ(k)_2.",
    "W10-PE003": "Lire a_(mk_1+n,k_2), avec le séparateur d’indices.",
    "W10-PE004": "Lire a_(k_1,k_2), et non a_(k_2,k_3).",
    "W10-PE005": "Reconstruire (A) sous la forme a_(m_1k_1+n_1k_2+α_1, m_2k_1+n_2k_2+α_2).",
    "W10-PE006": "Supprimer le facteur m surnuméraire : (rk+s)k-(mk+n)=0.",
    "W10-SE001": "Insérer la qualification « non identique » avant l’affirmation que la dimension de l’espace fixe est <2.",
    "W10-SE002": "Remplacer p²-1 par p²-2 dans le nombre de scalaires non identiques qui déplacent toute lettre non nulle; l’ordre du sous-groupe reste p²-1.",
    "W11-PE001": "Dans la table des matières, remplacer le renvoi 1 par le chiffre romain v.",
}


FRENCH_ERRATA_TITLES = {
    "W02-PE001": "Une simple coquille dans l’Introduction de Picard",
    "W03-PE001": "La lettre correcte dans l’expression conjuguée",
    "W03-PE002": "Le signe de l’intervalle conjugué",
    "W03-PE003": "La valeur de la seconde racine",
    "W04-SE001": "Quand le quotient est défini",
    "W04-SE002": "La dérivabilité ne suit pas automatiquement",
    "W04-SE003": "L’inverse doit être choisi ou unique",
    "W04-SE004": "La continuité nécessaire à l’argument des extrema",
    "W05-SE001": "Au-delà de la liste d’exceptions imprimée",
    "W05-SE002": "Les abaissements exceptionnels de degrés supérieurs",
    "W06-PE001": "Une reconstruction symétrique de la formule d’itération",
    "W06-SE001": "La condition qui rend l’inégalité stricte",
    "W07-SE001": "Un mauvais exemple d’impossibilité par radicaux",
    "W07-SE002": "Les coefficients doivent être non nuls",
    "W07-SE003": "Le cas oublié où la dérivée s’annule",
    "W07-SE004": "La racine nulle doit aussi être comptée",
    "W07-SE005": "Isoler les éléments de degré exact",
    "W08-PE001": "Le représentant manquant dans le cas p=11",
    "W08-PE002": "Il s’agit d’une réduction, non d’une équation",
    "W09-PE001": "Un démonstratif fautif",
    "W09-PE002": "Un accent manquant",
    "W09-SE001": "Le pas de Bézout qui complète le lemme III",
    "W09-SE002": "La bonne forme du théorème d’indice",
    "W09-SE003": "Pourquoi le sous-groupe obtenu est normal",
    "W09-SE004": "Choisir un coefficient de Fourier non nul",
    "W09-SE005": "Les hypothèses de Kummer nécessaires",
    "W09-SE006": "L’identité est l’exception oubliée",
    "W10-PE001": "Un indice répété par erreur",
    "W10-PE002": "La parenthèse appartient à l’indice",
    "W10-PE003": "Le second indice omis",
    "W10-PE004": "La paire d’indices correcte",
    "W10-PE005": "La transformation affine rétablie",
    "W10-PE006": "Un facteur surnuméraire dans l’équation des points fixes",
    "W10-SE001": "Exclure l’identité dans l’argument de dimension",
    "W10-SE002": "Le compte des scalaires non identiques",
    "W11-PE001": "Le bon renvoi à l’Introduction",
}


FRENCH_PRINTED_FORMS = {
    "W02-PE001": "« déveveloppent »",
    "W03-PE001": "a + 1/(-1/B) = a - B",
    "W03-PE002": "« compris entre 0 et 1 »",
    "W03-PE003": "x = 3 - 1/A",
    "W04-SE001": "un quotient affirmé pour tous x et h, même lorsque son dénominateur s’annule",
    "W04-SE002": "« ce qui démontre, a priori, l’existence des fonctions dérivées »",
    "W04-SE003": "« donc on doit avoir aussi P = φ(k) »",
    "W04-SE004": "l’existence d’un ou plusieurs maxima et minima sans hypothèse de continuité",
    "W05-SE001": "une liste finie présentée comme couvrant les exceptions primitives résolubles",
    "W05-SE002": "« pour des degrés supérieurs, les équations modulaires ne peuvent s’abaisser »",
    "W06-PE001": "la seconde formule d’itération imprimée, qui n’est pas symétrique à la première",
    "W06-SE001": "nX-xX′>0 et nY-xY′>0 sans condition garantissant la stricte positivité",
    "W07-SE001": "x²+x+1=0 modulo 2 comme prétendu exemple de racines non exprimables par radicaux",
    "W07-SE002": "l’usage de a^(m(p-1))=1 et a_1^(m(p-1))=1 sans exclure les coefficients nuls",
    "W07-SE003": "la méthode pgcd(F,F′) présentée comme suffisante dans tous les cas",
    "W07-SE004": "pgcd(F,x^(p-1)-1) comme recherche de toutes les solutions entières",
    "W07-SE005": "pgcd(F,x^(p^ν-1)-1) comme sélection des solutions de degré exact ν",
    "W08-PE001": "∞, 1, 3, 5, 5, 9",
    "W08-PE002": "« cette équation n’est pas possible dans les cas plus élevés »",
    "W09-PE001": "« celle fonction »",
    "W09-PE002": "« proprieté »",
    "W09-SE001": "la racine commune déclarée rationnelle sans le pas de pgcd et de Bézout",
    "W09-SE002": "une dichotomie en p après suppression de l’hypothèse qui définissait p comme premier",
    "W09-SE003": "la proposition révisée renvoyée au lecteur sans démonstration",
    "W09-SE004": "un coefficient de Fourier particulier choisi sans preuve qu’il soit non nul",
    "W09-SE005": "une affirmation de degré premier sans le contexte galoisien de Kummer nécessaire",
    "W09-SE006": "l’affirmation qu’une substitution affine ne fixe jamais deux lettres, sans exclure l’identité",
    "W10-PE001": "a_(k_1,k_1,k_3,…,k_μ)",
    "W10-PE002": "ψ(k)_2",
    "W10-PE003": "a_(mk_1+n k_2), avec un second indice omis",
    "W10-PE004": "a_(k_2,k_3)",
    "W10-PE005": "une paire affine dont les deux coordonnées ont été fusionnées",
    "W10-PE006": "(rk+s)k-m(mk+n)=0",
    "W10-SE001": "m<2 affirmé sans exclure la substitution identique",
    "W10-SE002": "p²-1 transformations non identiques qui déplaceraient toute lettre non nulle",
    "W11-PE001": "le renvoi « 1 » pour l’Introduction dans la table des matières",
}


FRENCH_PRIOR_NOTICE = {
    "W02-PE001": "Aucun erratum explicite antérieur n’a été retrouvé; les transcriptions modernes corrigent silencieusement la coquille.",
    "W03-PE001": "Aucun signalement explicite antérieur n’a été retrouvé dans le corpus consulté.",
    "W03-PE002": "Aucun signalement explicite antérieur n’a été retrouvé dans le corpus consulté.",
    "W03-PE003": "Aucun signalement explicite antérieur n’a été retrouvé dans le corpus consulté.",
    "W04-SE001": "Aucun signalement explicite antérieur n’a été retrouvé dans le corpus consulté.",
    "W04-SE002": "Aucun signalement explicite antérieur n’a été retrouvé dans le corpus consulté.",
    "W04-SE003": "Aucun signalement explicite antérieur n’a été retrouvé dans le corpus consulté.",
    "W04-SE004": "Aucun signalement explicite antérieur n’a été retrouvé dans le corpus consulté.",
    "W05-SE001": "La théorie moderne des groupes affines fournit le cadre correct; aucun signalement ancien de ce contre-exemple précis n’a été retrouvé.",
    "W05-SE002": "La note de Liouville de 1846 mentionne déjà les exceptions p=7 et p=11; elle est reproduite dans l’édition de 1897.",
    "W06-PE001": "Aucune émendation historique unique n’a été retrouvée; la formule proposée est donc présentée comme une reconstruction critique cohérente, non comme la lecture certaine du manuscrit.",
    "W06-SE001": "Aucun signalement explicite antérieur n’a été retrouvé dans le corpus consulté.",
    "W07-SE001": "Aucun signalement explicite antérieur n’a été retrouvé dans le corpus consulté.",
    "W07-SE002": "Aucun signalement explicite antérieur n’a été retrouvé dans le corpus consulté.",
    "W07-SE003": "Aucun signalement explicite antérieur n’a été retrouvé dans le corpus consulté.",
    "W07-SE004": "Aucun signalement explicite antérieur n’a été retrouvé dans le corpus consulté.",
    "W07-SE005": "Aucun signalement explicite antérieur n’a été retrouvé dans le corpus consulté.",
    "W08-PE001": "L’impression de 1846 porte déjà le chiffre 4; aucun erratum explicite n’a été retrouvé, mais le témoin correct est donc antérieur à 1897.",
    "W08-PE002": "Le mot correct figure en 1846 et Tannery signale explicitement la substitution en 1908.",
    "W09-PE001": "L’impression de 1846 porte déjà « cette fonction »; aucun signalement explicite ultérieur n’a été retrouvé.",
    "W09-PE002": "Aucun témoin antérieur sûr ni signalement explicite de cette coquille n’a été retrouvé.",
    "W09-SE001": "Tannery rapporte en 1908 que Galois lui-même jugeait la preuve insuffisante; aucune réparation publiée plus ancienne par Bézout n’a été retrouvée.",
    "W09-SE002": "Tannery décrit en 1908 la suppression de l’hypothèse de degré premier; une reconstruction moderne détaillée est parue en 2026.",
    "W09-SE003": "Tannery décrit en 1908 la révision de l’énoncé et la suppression de la preuve antérieure; aucune preuve publiée plus ancienne de cette forme précise n’a été retrouvée.",
    "W09-SE004": "Aucun signalement explicite antérieur n’a été retrouvé dans le corpus consulté.",
    "W09-SE005": "Aucun signalement explicite antérieur n’a été retrouvé dans le corpus consulté.",
    "W09-SE006": "Aucun signalement explicite antérieur n’a été retrouvé dans le corpus consulté.",
    "W10-PE001": "Tannery corrige explicitement cet indice en 1908.",
    "W10-PE002": "Tannery corrige explicitement cette notation en 1908.",
    "W10-PE003": "Tannery corrige explicitement cet indice en 1908.",
    "W10-PE004": "Aucun signalement explicite antérieur n’a été retrouvé; la correction est imposée par le contexte local.",
    "W10-PE005": "Tannery reconstruit explicitement la paire affine en 1908.",
    "W10-PE006": "Le facteur surnuméraire se trouve déjà dans l’impression de 1846; aucun erratum explicite n’a été retrouvé.",
    "W10-SE001": "Aucun signalement explicite antérieur n’a été retrouvé dans le corpus consulté.",
    "W10-SE002": "Aucun signalement explicite antérieur n’a été retrouvé dans le corpus consulté.",
    "W11-PE001": "La première correction sûrement datée retrouvée est une transcription Wikisource du témoin Harvard, modifiée le 22 juillet 2018; la liste d’errata de 1976 n’a pas pu être consultée au niveau de l’entrée.",
}


FRENCH_TASK_SUMMARIES = {
    "POST-P13-A001": "Les 36 erreurs ont reçu une réparation prouvée, un énoncé qualifié ou un contre-exemple; aucun octet diplomatique n’a changé.",
    "POST-P13-A002": "Le graphe de dépendances classe tous les effets en survie, survie sous hypothèses ajoutées ou blocage.",
    "POST-P13-A003": "La matrice d’antériorité couvre les 36 erreurs et les 15 variantes en distinguant signalement explicite, témoin antérieur correct, correction silencieuse, source inaccessible et absence de signalement trouvé.",
    "POST-P13-A004": "L’argument μ>ν survit : les deux dépendances rationnelles imposent ν|μ et μ|ν, donc μ=ν.",
    "POST-P13-A005": "La classification limitée aux degrés 9 et 25 est réfutée par un groupe affine primitif résoluble de degré 16 et d’ordre 288.",
    "POST-P13-A006": "La rangée p=11 est réparée avec 4; le stabilisateur a ordre 60 et indice 11 dans PSL(2,11).",
    "POST-P13-A007": "Le témoin de 1846 porte « réduction », celui de 1897 « équation »; Tannery signale explicitement la substitution en 1908.",
    "POST-P13-A008": "La relecture à 600 ppp de Tannery donne E′F″−E″F′=(π/2)√−1. La lecture antérieure commençant par F′F″ est écartée; sous la normalisation certifiée des périodes, cette forme déterminantale est équivalente à la relation imprimée de Legendre.",
    "POST-P13-A009": "Le témoin de 1846 confirme « cette fonction »; la coquille « proprieté » est établie par le témoin de 1897, sans comparaison 1846 sûre pour ce jeton.",
    "POST-P13-A010": "Le lemme III est complété par un argument de pgcd/Bézout dans K(V)[X], fermant la proposition I et les usages ultérieurs de la résolvante.",
    "POST-P13-A011": "Les propositions II et III sont réparées par les théorèmes d’intersection de corps, d’indice et de normalité; la généralité en degré composé est réfutée.",
    "POST-P13-A012": "Le coefficient de Fourier fixé peut s’annuler; l’inversion de Fourier garantit le choix d’un coefficient non trivial non nul.",
    "POST-P13-A013": "Les hypothèses de Kummer/normalité et la qualification « non identique » sont rétablies; la proposition VIII survit et l’énoncé non qualifié de VI est réfuté.",
    "POST-P13-A014": "Le corpus W09 a été collationné contre 1846, Tannery 1908 et la littérature critique moderne, en séparant antériorité et absence de signalement.",
    "W10-DA001": "La preuve du degré puissance d’un premier est complétée via un sous-groupe normal minimal élémentaire-abélien, transitif et régulier.",
    "W10-DA002": "La linéarité affine vaut sous les hypothèses héritées de primitivité et résolubilité finies; elle est fausse sans ces hypothèses.",
    "W10-DA003": "La prémisse de commutation deux à deux est rejetée : des transformations projectives conjuguées explicites sur P¹(F7) ne commutent pas.",
    "W10-DA004": "Les six réparations de notation/formule et les deux exclusions de l’identité sont propagées; l’inférence terminale p=3 reste bloquée par W10-DA003.",
    "W11-DA001": "La première correction sûrement datée du renvoi de table des matières est la page Wikisource du témoin Harvard, modifiée le 22 juillet 2018.",
    "W11-DA002": "L’exemplaire indépendant ETH Rar 4575 et son OCR résolvent le numéro d’imprimeur en 24572, cinq chiffres; l’ancienne prémisse de quatre chiffres est écartée.",
    "W11-DA003": "La topologie terminale est prouvée : blanc PDF091, table PDF092, colophon PDF093, puis trois blancs distincts PDF094–096.",
}


FRENCH_TASK_TITLES = {
    "POST-P13-A001": "Vérification générale des corrections",
    "POST-P13-A002": "Effets des corrections sur les arguments ultérieurs",
    "POST-P13-A003": "Recherche des corrections et signalements antérieurs",
    "POST-P13-A004": "L’argument sur les degrés μ et ν",
    "POST-P13-A005": "La prétendue liste exhaustive des degrés 9 et 25",
    "POST-P13-A006": "Le cas exceptionnel p=11",
    "POST-P13-A007": "L’histoire du mot « réduction »",
    "POST-P13-A008": "La formule manuscrite de la relation de Legendre",
    "POST-P13-A009": "Deux petites fautes du mémoire sur les radicaux",
    "POST-P13-A010": "Une preuve complète du lemme III",
    "POST-P13-A011": "Les propositions II et III sous leur forme correcte",
    "POST-P13-A012": "Le coefficient de Fourier dans la construction radicale",
    "POST-P13-A013": "Les hypothèses cachées des propositions VI à VIII",
    "POST-P13-A014": "Collation historique du mémoire sur les radicaux",
    "W10-DA001": "Pourquoi le degré est une puissance d’un nombre premier",
    "W10-DA002": "Quand la représentation affine est justifiée",
    "W10-DA003": "La commutation supposée des substitutions conjuguées",
    "W10-DA004": "Propagation des corrections dans le fragment sur les équations primitives",
    "W11-DA001": "L’histoire du mauvais numéro de page",
    "W11-DA002": "Le numéro d’imprimeur : 24572",
    "W11-DA003": "Les dernières pages et les feuillets blancs",
}


FRENCH_OPEN_SUMMARIES = {
    "W01-U001": "Signature pâle du portrait PDF019 : il manque une image indépendante résolue caractère par caractère ou une source documentant la planche.",
    "W01-U002": "Relation entre les portraits PDF019 et PDF021 : il manque une provenance indépendante permettant de les comparer sans dédupliquer silencieusement les témoins.",
    "W01-U003": "Légende du ruban de l’ornement d’éditeur : il manque une image plus fidèle ou un dossier d’imprimeur permettant une expansion caractère par caractère.",
}


FRENCH_OPEN_TITLES = {
    "W01-U001": "La signature pâle sous le portrait",
    "W01-U002": "Deux images du portrait, une relation encore inconnue",
    "W01-U003": "La devise difficile à lire de l’ornement d’éditeur",
}


def build_supplement(
    errata: list[dict[str, str]],
    tasks: list[dict[str, str]],
    open_records: list[dict[str, str]],
    prior_notice: list[dict[str, str]],
) -> int:
    summary = validate_post_p13_inputs(errata, tasks, open_records, prior_notice)
    styles = supplement_styles()
    width, height = A4
    frame = Frame(
        20 * mm,
        20 * mm,
        width - 40 * mm,
        height - 38 * mm,
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
    )
    doc = BaseDocTemplate(
        str(SUPPLEMENT_PDF),
        pagesize=A4,
        invariant=1,
        title="Évariste Galois — Notes critiques et corrections",
        author="Manuscript Typesetting Project; OpenAI GPT-5.6 Sol Pro; OpenAI GPT-5.6 Sol Ultra",
        subject="Notes critiques accompagnant la transcription diplomatique française de 1897",
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=20 * mm,
    )
    doc.addPageTemplates(PageTemplate(id="supplement", frames=[frame], onPage=supplement_page))

    story = [
        Spacer(1, 16 * mm),
        Paragraph("Notes critiques et corrections", styles["SupplementTitle"]),
        Paragraph(
            "Un guide de lecture des erreurs imprimées, preuves incomplètes et variantes historiques",
            styles["SupplementSubtitle"],
        ),
        HRFlowable(width="70%", thickness=0.8, color=colors.HexColor("#7C93AA")),
        Spacer(1, 7 * mm),
        Paragraph(
            f"DOI exact de la version : <b>{EXACT_DOI}</b><br/>"
            f"DOI conceptuel stable : <b>{CONCEPT_DOI}</b><br/>"
            f"Version : <b>{VERSION}</b>",
            styles["SupplementSubtitle"],
        ),
        Spacer(1, 3 * mm),
        Paragraph(
            "Ces notes sont publiées à côté du témoin diplomatique, jamais à sa place. "
            "Les 78 pages de la transcription de 1897 restent inchangées. Les corrections proposées "
            "sont expliquées ici en langage courant; leurs démonstrations et leurs sources complètes "
            "se trouvent dans l’archive de preuves.",
            styles["BodyUnicode"],
        ),
        Paragraph(
            "Le travail critique a examiné trente-six erreurs imprimées ou mathématiques et "
            "vingt et une questions de preuve, de propagation ou d’histoire éditoriale. La plupart "
            "ont reçu une preuve ou une réparation, et deux affirmations ont dû être rejetées. "
            "Les vingt et une questions ont désormais une conclusion. Trois lectures "
            "iconographiques héritées demeurent ouvertes dans l’ensemble du projet.",
            styles["BodyUnicode"],
        ),
        Paragraph(
            "Avoir achevé l’examen ne signifie pas que tout est résolu. Trois lectures iconographiques "
            "attendent encore de meilleurs témoins. Le détail de ce qui a été vérifié et de ce qui manque est donné "
            "à la fin de ces notes.",
            styles["BodyUnicode"],
        ),
        PageBreak(),
        Paragraph("1. Comment lire ces notes", styles["Section"]),
        Paragraph(
            "Ces notices examinent les erreurs repérées dans le témoin de 1897. Chacune a reçu "
            "une conclusion, sans modifier la transcription diplomatique. Une note peut corriger "
            "un signe, ajouter une hypothèse, compléter une preuve ou rejeter une "
            "affirmation par contre-exemple; elle ne réécrit jamais la page diplomatique.",
            styles["BodyUnicode"],
        ),
        Paragraph(
            "La recherche d’antériorité répond à une question distincte : la correction avait-elle "
            "déjà été imprimée, collationnée ou signalée? Une impression antérieure correcte n’est "
            "pas la même chose qu’un erratum explicite, et l’absence de signalement retrouvé n’est "
            "pas une preuve que personne n’avait jamais vu le problème.",
            styles["BodyUnicode"],
        ),
        Paragraph(
            "Les notes emploient une formulation brève afin de ne pas interrompre la lecture. Les "
            "preuves, contre-exemples, comparaisons de témoins et recherches bibliographiques restent "
            "consultables dans le dossier documentaire joint à la publication.",
            styles["BodyUnicode"],
        ),
        PageBreak(),
        Paragraph("2. Corrections et précisions", styles["Section"]),
        Paragraph(
            "Chaque notice reproduit la forme imprimée, explique la lecture proposée et indique "
            "si une correction ou un signalement antérieur a été retrouvé. Les démonstrations "
            "complètes et les données de recherche sont conservées dans l’archive de preuves.",
            styles["BodyUnicode"],
        ),
    ]

    for row in errata:
        rid = row["error_id"]
        coords = f"PDF {row.get('pdf_page1', '')} / {row.get('jp2_leaf', '')}".strip(" /")
        story.append(Paragraph(safe(FRENCH_ERRATA_TITLES[rid]), styles["Record"]))
        story.append(
            Paragraph(
                f"<b>Dans l’édition de 1897 :</b> {safe(FRENCH_PRINTED_FORMS[rid])}",
                styles["Field"],
            )
        )
        story.append(
            Paragraph(
                f"<b>Ce qu’il faut comprendre :</b> {safe(FRENCH_REPAIRS[rid])}",
                styles["Field"],
            )
        )
        story.append(
            Paragraph(
                f"<b>Histoire éditoriale :</b> {safe(FRENCH_PRIOR_NOTICE[rid])}",
                styles["Field"],
            )
        )
        story.append(
            Paragraph(
                f"<font color='#667788'>Emplacement dans le témoin : {safe(coords)}</font>",
                styles["Small"],
            )
        )
        story.append(HRFlowable(width="100%", thickness=0.35, color=colors.HexColor("#D7DEE6")))

    story.extend(
        [
            PageBreak(),
            Paragraph("3. Ce que l’examen approfondi a établi", styles["Section"]),
            Paragraph(
                "Les questions suivantes ont demandé davantage qu’une correction locale : reprise "
                "d’une preuve, comparaison de témoins ou recherche historique. Lorsqu’une question "
                "reste sans réponse, la limite est indiquée au lieu d’être comblée par conjecture.",
                styles["BodyUnicode"],
            ),
        ]
    )
    for row in tasks:
        task_id = row["task_id"]
        story.append(
            Paragraph(
                safe(FRENCH_TASK_TITLES[task_id]),
                styles["Record"],
            )
        )
        story.append(
            Paragraph(
                safe(FRENCH_TASK_SUMMARIES[task_id]),
                styles["Field"],
            )
        )
        story.append(HRFlowable(width="100%", thickness=0.35, color=colors.HexColor("#D7DEE6")))

    story.extend(
        [
            PageBreak(),
            Paragraph("4. Ce que nous ne savons pas encore", styles["Section"]),
            Paragraph(
                "Trois questions restent ouvertes. Elles concernent des images trop faibles ou une "
                "provenance encore inconnue et sont conservées ici sans conjecture.",
                styles["BodyUnicode"],
            ),
        ]
    )
    for row in open_records:
        rid = row["record_id"]
        story.append(Paragraph(safe(FRENCH_OPEN_TITLES[rid]), styles["Record"]))
        story.append(
            Paragraph(
                safe(FRENCH_OPEN_SUMMARIES[rid]),
                styles["Field"],
            )
        )
        story.append(HRFlowable(width="100%", thickness=0.35, color=colors.HexColor("#D7DEE6")))

    story.extend(
        [
            PageBreak(),
            Paragraph("5. Qui a préparé cette édition", styles["Section"]),
            Paragraph(
                "La recherche critique et le dossier documentaire ont été produits par OpenAI "
                "GPT-5.6 Sol Pro. L’intégration dans les lecteurs français et anglais, la mise en "
                "relation des DOI, l’ingénierie de publication et la QA indépendante ont été "
                "effectuées par OpenAI GPT-5.6 Sol Ultra pour le Manuscript Typesetting Project.",
                styles["BodyUnicode"],
            ),
            Paragraph(
                "L’archive de preuves contient les tableaux machine-lisibles des corrections, des "
                "dépendances, des recherches historiques et des questions ouvertes. Le rapport "
                "de recherche original y est conservé comme source documentée; "
                "la présente mise en page, plus courte et francophone, est celle destinée au lecteur.",
                styles["BodyUnicode"],
            ),
            Paragraph(
                "Les détails de recherche — adresses, dates d’accès, requêtes, témoins et citations — "
                "restent disponibles dans cette archive pour qui souhaite refaire ou prolonger "
                "l’enquête. Les notes destinées au lecteur évitent volontairement ces détails techniques.",
                styles["BodyUnicode"],
            ),
            Spacer(1, 8 * mm),
            Paragraph(
                "Fin des notes critiques - trois questions restent explicitement ouvertes.",
                styles["SupplementSubtitle"],
            ),
        ]
    )
    doc.build(story)
    return len(PdfReader(str(SUPPLEMENT_PDF)).pages)

def draw_wrapped(
    c: canvas.Canvas,
    text: str,
    x: float,
    y: float,
    width: float,
    font: str,
    size: float,
    leading: float,
    color=colors.HexColor("#252525"),
) -> float:
    words = text.split()
    line: list[str] = []
    lines: list[str] = []
    for word in words:
        trial = " ".join(line + [word])
        if pdfmetrics.stringWidth(trial, font, size) <= width or not line:
            line.append(word)
        else:
            lines.append(" ".join(line))
            line = [word]
    if line:
        lines.append(" ".join(line))
    c.setFont(font, size)
    c.setFillColor(color)
    for item in lines:
        c.drawString(x, y, item)
        y -= leading
    return y


def front_header(c: canvas.Canvas, label: str) -> None:
    width, height = A4
    c.setFillColor(colors.HexColor("#17365D"))
    c.rect(0, height - 18 * mm, width, 18 * mm, fill=1, stroke=0)
    c.setFont("Arial-Bold", 9)
    c.setFillColor(colors.white)
    c.drawString(18 * mm, height - 11.5 * mm, label)
    c.setStrokeColor(colors.HexColor("#C8D3DF"))
    c.line(18 * mm, 16 * mm, width - 18 * mm, 16 * mm)
    c.setFont("Arial", 7.5)
    c.setFillColor(colors.HexColor("#52677D"))
    c.drawString(18 * mm, 10 * mm, f"{VERSION} · {EXACT_DOI}")


def build_front_matter(diplomatic_pages: int, supplement_pages: int) -> None:
    width, height = A4
    c = canvas.Canvas(
        str(FRONT_PDF),
        pagesize=A4,
        pageCompression=1,
        invariant=1,
    )
    c.setTitle("Évariste Galois — Œuvres mathématiques (1897): linked reader")
    c.setAuthor("Manuscript Typesetting Project with OpenAI Codex")

    # Page 1: title and publication identity.
    c.setFillColor(colors.HexColor("#17365D"))
    c.rect(0, 0, width, height, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#DCE8F3"))
    c.setFont("Arial", 10)
    c.drawCentredString(width / 2, height - 32 * mm, "MANUSCRIPT TYPESETTING PROJECT")
    c.setFillColor(colors.white)
    c.setFont("TimesNewRoman-Bold", 28)
    c.drawCentredString(width / 2, height - 62 * mm, "Évariste Galois")
    c.setFont("TimesNewRoman-Bold", 23)
    c.drawCentredString(width / 2, height - 77 * mm, "Œuvres mathématiques (1897)")
    c.setStrokeColor(colors.HexColor("#7FA6C9"))
    c.setLineWidth(1)
    c.line(40 * mm, height - 88 * mm, width - 40 * mm, height - 88 * mm)
    c.setFont("Arial", 13)
    c.setFillColor(colors.HexColor("#DCE8F3"))
    c.drawCentredString(width / 2, height - 103 * mm, "Transcription diplomatique et notes critiques")
    c.setFont("Arial", 10.5)
    c.drawCentredString(width / 2, height - 116 * mm, "Diplomatic transcription with critical notes")
    c.setFillColor(colors.HexColor("#EFF5FA"))
    c.roundRect(32 * mm, height - 186 * mm, width - 64 * mm, 46 * mm, 4 * mm, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#17365D"))
    c.setFont("Arial-Bold", 10.5)
    c.drawString(40 * mm, height - 153 * mm, "DOI conceptuel stable")
    c.setFont("Arial", 10.5)
    c.drawString(89 * mm, height - 153 * mm, CONCEPT_DOI)
    c.setFont("Arial-Bold", 10.5)
    c.drawString(40 * mm, height - 165 * mm, "DOI exact de cette version")
    c.setFont("Arial", 10.5)
    c.drawString(89 * mm, height - 165 * mm, EXACT_DOI)
    c.setFont("Arial-Bold", 10.5)
    c.drawString(40 * mm, height - 177 * mm, "Version")
    c.setFont("Arial", 10.5)
    c.drawString(89 * mm, height - 177 * mm, VERSION)
    c.setFillColor(colors.HexColor("#DCE8F3"))
    c.setFont("Arial", 9.5)
    c.drawCentredString(
        width / 2,
        29 * mm,
        "Édition française fidèle à la source · témoin de 1897 préservé · appareil critique public",
    )
    c.showPage()

    # Page 2: linked contents; link rectangles are added after merge.
    front_header(c, "SOMMAIRE")
    c.setFont("TimesNewRoman-Bold", 22)
    c.setFillColor(colors.HexColor("#17365D"))
    c.drawString(22 * mm, height - 38 * mm, "Contenu du lecteur")
    entries = [
        ("Portée et architecture éditoriale", 3, height - 65 * mm),
        ("Vérification et sources", 4, height - 88 * mm),
        ("Transcription diplomatique de 1897", 5, height - 111 * mm),
        ("Notes critiques et corrections", 5 + diplomatic_pages, height - 134 * mm),
    ]
    for title, page_no, y in entries:
        c.setFillColor(colors.HexColor("#F2F6FA"))
        c.roundRect(22 * mm, y - 9 * mm, width - 44 * mm, 15 * mm, 2.5 * mm, fill=1, stroke=0)
        c.setFont("Arial-Bold", 10.5)
        c.setFillColor(colors.HexColor("#1E4E79"))
        c.drawString(28 * mm, y - 1 * mm, title)
        c.setFont("Arial", 10.5)
        c.drawRightString(width - 28 * mm, y - 1 * mm, str(page_no))
    c.setFont("Arial", 9)
    c.setFillColor(colors.HexColor("#52677D"))
    c.drawString(22 * mm, height - 163 * mm, "Les entrées bleues sont cliquables dans le PDF final.")
    c.showPage()

    # Page 3: editorial architecture.
    front_header(c, "PORTÉE DE LA PUBLICATION")
    c.setFont("TimesNewRoman-Bold", 21)
    c.setFillColor(colors.HexColor("#17365D"))
    c.drawString(22 * mm, height - 38 * mm, "Ce que publie cette version")
    y = height - 53 * mm
    paragraphs = [
        (
            "Couche diplomatique.",
            "Une transcription LaTeX moderne complète de 78 pages couvrant les pages physiques PDF001–PDF096 des Œuvres mathématiques de 1897. Les erreurs imprimées et les formes propres au témoin restent inchangées dans cette couche.",
        ),
        (
            "Notes critiques.",
            "Des notes lisibles expliquant trente-six erreurs imprimées ou mathématiques, les preuves qui demandaient à être complétées et ce que les témoins de 1846, 1897 et 1908 permettent d’établir. Les vingt et une questions de recherche ont reçu une conclusion; trois lectures iconographiques héritées demeurent ouvertes.",
        ),
        (
            "Autorité.",
            "Le paquet d’images maîtresses à 600 ppp contrôle les formules, tableaux, marginalia, ratures et notations manuscrites. Les PDF dérivés et l’OCR ne servent que de témoins de repérage.",
        ),
        (
            "Ce que cette édition ne prétend pas résoudre.",
            "Cette version publie un examen critique achevé dans un périmètre clairement défini. Les vingt et une questions de recherche ont reçu une conclusion; trois lectures iconographiques héritées attendent toujours de meilleurs témoins. Elle ne prétend donc pas que toute question philologique est résolue.",
        ),
    ]
    for heading, body in paragraphs:
        c.setFont("Arial-Bold", 10.5)
        c.setFillColor(colors.HexColor("#1E4E79"))
        c.drawString(22 * mm, y, heading)
        y = draw_wrapped(c, body, 22 * mm, y - 6 * mm, width - 44 * mm, "Arial", 9.2, 4.8 * mm)
        y -= 6 * mm
    c.showPage()

    # Page 4: validation and provenance.
    front_header(c, "VÉRIFICATION DE L’ÉDITION")
    c.setFont("TimesNewRoman-Bold", 21)
    c.setFillColor(colors.HexColor("#17365D"))
    c.drawString(22 * mm, height - 38 * mm, "Ce qui a été vérifié")
    c.setFillColor(colors.HexColor("#E8F3EC"))
    c.roundRect(22 * mm, height - 78 * mm, width - 44 * mm, 28 * mm, 3 * mm, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#1D6434"))
    c.setFont("Arial-Bold", 18)
    c.drawCentredString(width / 2, height - 63 * mm, "TRANSCRIPTION ET NOTES CRITIQUES : VÉRIFIÉES")
    c.setFont("Arial", 9.2)
    c.setFillColor(colors.HexColor("#252525"))
    lines = [
        "La transcription couvre les 96 pages physiques du volume de 1897, y compris les feuillets blancs et les pages exclues explicitement.",
        "Les 78 pages diplomatiques reproduisent le texte, les formules, les tableaux et la disposition du témoin audité.",
        "Les corrections critiques sont présentées séparément; aucune n’a été substituée silencieusement au texte historique.",
        "Les preuves, contre-exemples et conséquences mathématiques ont été recalculés et consignés dans le dossier documentaire.",
        "Les impressions de 1846 et les notes de Tannery de 1908 ont été comparées chaque fois qu’elles permettent d’éclairer une correction.",
        "Trois questions restent ouvertes et sont décrites sans conjecture à la fin des notes critiques.",
        "Deux constructions indépendantes du paquet de publication ont produit exactement les mêmes fichiers.",
    ]

    y = height - 94 * mm
    for line in lines:
        c.setFillColor(colors.HexColor("#1E4E79"))
        c.circle(25 * mm, y + 1.4 * mm, 1.1 * mm, fill=1, stroke=0)
        y = draw_wrapped(c, line, 30 * mm, y + 3 * mm, width - 52 * mm, "Arial", 8.7, 4.5 * mm)
        y -= 4 * mm
    c.setFont("Arial-Bold", 9.5)
    c.setFillColor(colors.HexColor("#17365D"))
    c.drawString(22 * mm, 29 * mm, "Les trois questions encore ouvertes sont signalées sans empêcher l’accès aux résultats établis.")
    c.save()


def merge_reader(front_pages: int, diplomatic_pages: int, supplement_pages: int) -> None:
    writer = PdfWriter()
    for source in (FRONT_PDF, DIPLOMATIC_PDF, SUPPLEMENT_PDF):
        reader = PdfReader(str(source))
        for page in reader.pages:
            writer.add_page(page)

    writer.add_metadata(
        {
            "/Title": "Évariste Galois — Œuvres mathématiques (1897) : transcription diplomatique, corrections et notes critiques",
            "/Author": "Galois, Évariste; Manuscript Typesetting Project with OpenAI Codex",
            "/Subject": "Transcription diplomatique française fidèle à la source, accompagnée de corrections et de notes critiques distinctes",
            "/Keywords": "Évariste Galois, Œuvres mathématiques, transcription diplomatique, notes critiques, édition critique, théorie de Galois",
            "/DOI": EXACT_DOI,
            "/ConceptDOI": CONCEPT_DOI,
        }
    )
    writer.add_outline_item("Identité de la publication", 0)
    writer.add_outline_item("Sommaire", 1)
    writer.add_outline_item("Portée de la publication", 2)
    writer.add_outline_item("Vérification de l’édition", 3)
    writer.add_outline_item("Transcription diplomatique de 1897", front_pages)
    supplement_parent = writer.add_outline_item(
        "Notes critiques et corrections", front_pages + diplomatic_pages
    )
    supplement_reader = PdfReader(str(SUPPLEMENT_PDF))
    section_needles = [
        ("Comment lire ces notes", "1. Comment lire ces notes"),
        ("Corrections et précisions", "2. Corrections et précisions"),
        ("Résultats de l’examen approfondi", "3. Ce que l’examen approfondi a établi"),
        ("Ce que nous ne savons pas", "4. Ce que nous ne savons pas encore"),
        ("Préparation de l’édition", "5. Qui a préparé cette édition"),
    ]
    section_pages = {}
    for title, needle in section_needles:
        matches = [
            index
            for index, page in enumerate(supplement_reader.pages)
            if needle in (page.extract_text() or "")
        ]
        if len(matches) != 1:
            raise RuntimeError(f"Supplement section marker drift for {needle!r}: {matches!r}")
        section_pages[title] = matches[0]
        writer.add_outline_item(
            title,
            front_pages + diplomatic_pages + matches[0],
            parent=supplement_parent,
        )

    # Clickable rectangles on visible contents page (page index 1).
    width, height = A4
    toc_targets = [
        (2, height - 74 * mm, height - 57 * mm),
        (3, height - 97 * mm, height - 80 * mm),
        (front_pages, height - 120 * mm, height - 103 * mm),
        (front_pages + diplomatic_pages, height - 143 * mm, height - 126 * mm),
    ]
    for target, y1, y2 in toc_targets:
        writer.add_annotation(
            page_number=1,
            annotation=Link(
                rect=(22 * mm, y1, width - 22 * mm, y2),
                target_page_index=target,
            ),
        )

    # Language and DOI metadata are useful even for offline copies.
    root = writer._root_object
    root[NameObject("/Lang")] = TextStringObject("fr")
    with FINAL_PDF.open("wb") as handle:
        writer.write(handle)


def main() -> None:
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    FINAL_PDF.parent.mkdir(parents=True, exist_ok=True)
    register_fonts()
    errata = read_rows(ERRATA_CSV)
    tasks = read_rows(TASKS_CSV)
    open_records = read_rows(OPEN_CSV)
    prior_notice = read_rows(PRIOR_NOTICE_CSV)
    diplomatic_pages = len(PdfReader(str(DIPLOMATIC_PDF)).pages)
    supplement_pages = build_supplement(errata, tasks, open_records, prior_notice)
    build_front_matter(diplomatic_pages, supplement_pages)
    front_pages = len(PdfReader(str(FRONT_PDF)).pages)
    merge_reader(front_pages, diplomatic_pages, supplement_pages)
    final_pages = len(PdfReader(str(FINAL_PDF)).pages)
    expected = front_pages + diplomatic_pages + supplement_pages
    if final_pages != expected:
        raise RuntimeError(f"Page-count mismatch: {final_pages} != {expected}")
    print(
        f"Built {FINAL_PDF}\n"
        f"front={front_pages} diplomatic={diplomatic_pages} "
        f"supplement={supplement_pages} total={final_pages}"
    )


if __name__ == "__main__":
    main()
