"""Génère reports/rapport_projet.pdf : documentation de la partie Azure (Phase 2).

Usage : python reports/build_report.py
"""
from pathlib import Path

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parent
SHOT = ROOT / "screenshots"
OUT = ROOT / "rapport_projet.pdf"

pdfmetrics.registerFont(TTFont("Arial", "C:/Windows/Fonts/arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", "C:/Windows/Fonts/arialbd.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Italic", "C:/Windows/Fonts/ariali.ttf"))
pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold", italic="Arial-Italic", boldItalic="Arial-Bold")

BLUE = colors.HexColor("#0F4C81")
GREY = colors.HexColor("#5A6270")
LIGHT = colors.HexColor("#EEF3F8")
NOTE_BG = colors.HexColor("#FFF7E6")
NOTE_BORDER = colors.HexColor("#E8A33D")
ORANGE = colors.HexColor("#B45309")

ss = getSampleStyleSheet()
S = {
    "title": ParagraphStyle("title", parent=ss["Title"], fontName="Arial-Bold", fontSize=24, leading=30, textColor=BLUE),
    "subtitle": ParagraphStyle("subtitle", fontName="Arial", fontSize=13, leading=18, alignment=TA_CENTER, textColor=GREY),
    "tocTitle": ParagraphStyle("tocTitle", fontName="Arial-Bold", fontSize=17, leading=22, textColor=BLUE, spaceAfter=8),
    "h1": ParagraphStyle("h1", fontName="Arial-Bold", fontSize=17, leading=22, textColor=BLUE, spaceBefore=6, spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName="Arial-Bold", fontSize=13, leading=17, textColor=BLUE, spaceBefore=10, spaceAfter=5),
    "body": ParagraphStyle("body", fontName="Arial", fontSize=10, leading=14, spaceAfter=5),
    "bullet": ParagraphStyle("bullet", fontName="Arial", fontSize=10, leading=14, leftIndent=14, bulletIndent=4, spaceAfter=2),
    "note": ParagraphStyle("note", fontName="Arial", fontSize=9.5, leading=13, leftIndent=12, bulletIndent=2, spaceAfter=2),
    "noteTitle": ParagraphStyle("noteTitle", fontName="Arial-Bold", fontSize=9.5, leading=13, textColor=ORANGE, spaceAfter=3),
    "caption": ParagraphStyle("caption", fontName="Arial-Italic", fontSize=8.5, leading=11, textColor=GREY, alignment=TA_CENTER, spaceAfter=10),
    "cell": ParagraphStyle("cell", fontName="Arial", fontSize=8.5, leading=11),
    "cellb": ParagraphStyle("cellb", fontName="Arial-Bold", fontSize=8.5, leading=11, textColor=colors.white),
    "pending": ParagraphStyle("pending", fontName="Arial-Italic", fontSize=10, leading=14, textColor=ORANGE, spaceAfter=6),
    "toc1": ParagraphStyle("toc1", fontName="Arial-Bold", fontSize=11, leading=16),
    "toc2": ParagraphStyle("toc2", fontName="Arial", fontSize=10, leading=14, leftIndent=16),
}
W = A4[0] - 4 * cm


class Doc(SimpleDocTemplate):
    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name in ("h1", "h2"):
            self.notify("TOCEntry", (0 if f.style.name == "h1" else 1, f.getPlainText(), self.page))


story = []
P = lambda t, s="body": story.append(Paragraph(t, S[s]))
H1 = lambda t: story.append(Paragraph(t, S["h1"]))
H2 = lambda t: story.append(Paragraph(t, S["h2"]))
PENDING = lambda t: P("À compléter : " + t, "pending")


def bullets(items):
    for it in items:
        story.append(Paragraph(it, S["bullet"], bulletText="•"))
    story.append(Spacer(1, 4))


def choices(items):
    """Encadré « Choix effectués » : explique brièvement les choix inhabituels de l'étape."""
    content = [Paragraph("Choix effectués", S["noteTitle"])] + [Paragraph(it, S["note"], bulletText="•") for it in items]
    box = Table([[content]], colWidths=[W])
    box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NOTE_BG),
        ("LINEBEFORE", (0, 0), (0, -1), 3, NOTE_BORDER),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(box)
    story.append(Spacer(1, 10))


def table(rows, widths=None):
    data = [[Paragraph(str(c), S["cellb"] if i == 0 else S["cell"]) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C9D3DE")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(t)
    story.append(Spacer(1, 10))


def img(name, caption, max_h=11 * cm):
    path = SHOT / name
    if not path.exists():
        PENDING(f"capture manquante ({name})")
        return
    w, h = PILImage.open(path).size
    dw, dh = W, W * h / w
    if dh > max_h:
        dh, dw = max_h, max_h * w / h
    story.append(KeepTogether([Image(str(path), width=dw, height=dh), Paragraph(caption, S["caption"])]))


# ------------------------------------------------------------------ Page de garde + sommaire
story += [Spacer(1, 5 * cm),
          Paragraph("Prévision de la consommation électrique", S["title"]),
          Paragraph("Pipeline Data &amp; Machine Learning sur Microsoft Azure", S["subtitle"]),
          Spacer(1, 1.2 * cm),
          Paragraph("Azure Data Factory · Azure Data Lake Storage Gen2 · Azure Machine Learning (Designer)", S["subtitle"]),
          Spacer(1, 4 * cm),
          Paragraph("Ismail DAKHLANI — Simplon, brief individuel", S["subtitle"]),
          Paragraph("Du 23/11/2026 au 27/11/2026", S["subtitle"]),
          PageBreak()]
toc = TableOfContents()
toc.levelStyles = [S["toc1"], S["toc2"]]
story += [Paragraph("Sommaire", S["tocTitle"]), toc, PageBreak()]

# ------------------------------------------------------------------ Architecture et ressources
H1("1. Architecture et ressources")
P("Flux : <b>datalake/input/</b> → Data Factory (Copy Data) → <b>datalake/raw/YYYY/MM/DD/</b> → datastore Azure ML → "
  "data asset → pipeline Designer (entraînement) → modèle enregistré → pipeline d'inférence.")
table([
    ["Ressource", "Nom", "Configuration"],
    ["Groupe de ressources", "artiDakhlani", "North Europe"],
    ["Compte de stockage (ADLS Gen2)", "electricconsumption1440", "Standard, LRS, espace de noms hiérarchique, accès anonyme désactivé, HTTPS, TLS 1.2"],
    ["Conteneur", "datalake", "Privé ; dossiers input/ et raw/YYYY/MM/DD/"],
    ["Data Factory", "ElectricFactory", "V2, North Europe ; pipeline pl_ingest_raw"],
    ["Workspace Azure ML", "mlw-electricconsumption2", "North Europe"],
    ["Datastore", "ds_datalake", "Azure Blob Storage, conteneur datalake, clé de compte"],
    ["Compute cluster", "cpu-cluster-d11 / cpu-cluster-d2", "CPU, Standard_D11_v2 (2 vCPU, 14 Go) puis Standard_D2_v2 (2 vCPU, 7 Go), Dedicated, min 0 / max 1 nœud, autoscale, arrêt après 120 s"],
    ["Modèle", "forecastingmodelv1", "Version 1, régression linéaire entraînée dans Designer"],
    ["Data asset", "pjme_raw", "Tabular, raw/**/*.csv"],
], [3.8 * cm, 4.2 * cm, W - 8 * cm])
choices(["Les captures des étapes 1 à 3 datent du 26/11. L'environnement ayant été réinitialisé le 27/11, les ressources ont été "
         "recréées à l'identique ; le workspace a été renommé <b>mlw-electricconsumption2</b> car l'ancien nom restait réservé "
         "(suppression réversible d'Azure ML)."])
story.append(PageBreak())

# ------------------------------------------------------------------ Étape 1
H1("2. Ingestion des données (Data Factory)")
img("01_storage_account.png", "Compte de stockage ADLS Gen2 : North Europe, LRS, espace de noms hiérarchique activé", max_h=10 * cm)
img("03_adf_create_basics.png", "Création de la Data Factory (V2, North Europe)", max_h=7 * cm)
img("04_linked_service_datalake.png", "Service lié ls_datalake vers le Data Lake — connexion réussie", max_h=10 * cm)
img("05_dataset_source_schema.png", "Validation de la structure du fichier source : colonnes Datetime et PJME_MW", max_h=7 * cm)
img("07_pipeline_validated.png", "Pipeline pl_ingest_raw (activité Copy Data) validé sans erreur", max_h=9 * cm)
img("09_copy_consistency_verified.png", "Exécution réussie : 4,07 Mo lus = 4,07 Mo écrits — « Consistency verified »", max_h=11 * cm)
choices([
    "<b>Source = zone input/ du Data Lake</b> : le CSV est déposé dans une zone d'atterrissage, puis Data Factory le copie vers raw/. "
    "Un seul service lié suffit pour la source et la destination.",
    "<b>Authentification par clé de compte</b> plutôt qu'identité managée : l'attribution du rôle IAM « Storage Blob Data Contributor » "
    "n'est pas autorisée sur le groupe de ressources. La clé est sélectionnée depuis l'abonnement et stockée chiffrée par Data Factory.",
    "<b>Vérification de cohérence activée</b> : preuve que 100 % des données copiées sont identiques à la source. "
    "Le compteur de lignes n'apparaît pas car la copie fichier vers fichier se fait en bloc.",
])

# ------------------------------------------------------------------ Étape 2
H1("3. Organisation du Data Lake")
img("02_container_datalake.png", "Conteneur privé datalake", max_h=6 * cm)
img("06_dataset_raw_dynamic_path.png", "Dataset de destination avec chemin dynamique", max_h=9 * cm)
img("10_raw_yyyy_mm_dd_file.png", "Fichier brut dans datalake/raw/2026/11/26/ (3,88 Mio, taille d'origine)", max_h=5 * cm)
choices([
    "<b>Chemin daté automatique</b> : @concat('raw/', formatDateTime(utcNow(), 'yyyy/MM/dd')). Le dossier raw/YYYY/MM/DD/ est créé "
    "par Data Factory à chaque exécution, horodaté par la date d'ingestion.",
    "<b>$logs</b> est un conteneur système créé par Azure (journaux du compte de stockage), il n'a pas été créé manuellement.",
    "L'option « Quote all text » du sink ajoute des guillemets autour des valeurs : les données sont identiques, mais une copie "
    "strictement octet pour octet nécessiterait des datasets Binary.",
])
story.append(PageBreak())

# ------------------------------------------------------------------ Étape 3
H1("4. Configuration d'Azure Machine Learning")
img("12_aml_workspace_overview.png", "Workspace Azure ML en North Europe", max_h=9 * cm)
img("13_aml_datastore.png", "Datastore ds_datalake connecté au conteneur datalake (dossiers input et raw visibles)", max_h=10 * cm)
img("14_compute_cluster_config.png", "Compute cluster : Standard_D11_v2, min 0 / max 1 nœud, 120 s avant réduction", max_h=10 * cm)
choices([
    "<b>Datastore de type « Azure Blob Storage »</b> : le type ADLS Gen2 d'Azure ML n'accepte qu'un principal de service ou une "
    "identité (droits IAM indisponibles). Un compte ADLS Gen2 est aussi accessible par son point d'accès Blob : mêmes fichiers.",
    "<b>Le datastore pointe sur le conteneur</b> datalake (fonctionnement d'Azure ML) ; le dossier raw/ est ciblé dans le data asset.",
    "<b>Standard_D11_v2 au lieu de Standard_DS11_v2</b> : DS11_v2 indisponible pour l'abonnement en North Europe. Même configuration "
    "(2 vCPU, 14 Go, CPU) ; seule différence : pas de disques SSD Premium, inutiles ici.",
    "<b>Dedicated plutôt que Low priority</b> : un nœud Low priority peut être interrompu ; avec min 0 nœud, le coût reste limité "
    "à la durée des exécutions.",
])

# ------------------------------------------------------------------ Étape 4
H1("5. Création du data asset")
img("15_data_asset_schema.png", "Data asset pjme_raw : schéma détecté (Datetime en date, PJME_MW en décimal)", max_h=5 * cm)
choices([
    "<b>Type Tabular</b> : format table lisible par les modules de Designer.",
    "<b>Chemin raw/**/*.csv</b> : tous les CSV de tous les sous-dossiers datés ; une nouvelle ingestion est prise en compte automatiquement.",
    "<b>« Tous les fichiers ont les mêmes en-têtes »</b> : chaque fichier quotidien contient sa propre ligne d'en-tête.",
])
story.append(PageBreak())

# ------------------------------------------------------------------ Étapes 5 à 8
H1("6. Pipeline d'entraînement dans Designer")
table([
    ["Étape du brief", "Module", "Paramétrage"],
    ["Statistiques", "Summarize Data", "Branche latérale sur pjme_raw"],
    ["Valeurs manquantes", "Clean Missing Data", "Toutes les colonnes, suppression de la ligne"],
    ["Doublons", "Remove Duplicate Rows", "Clé Datetime, première occurrence conservée"],
    ["Types", "Edit Metadata", "Datetime → DateTime"],
    ["Feature engineering", "Execute Python Script", "Tri par date + Hour, DayOfWeek, Month, Quarter, Year, DayOfYear"],
    ["Sélection", "Select Columns in Dataset", "PJME_MW + 6 variables temporelles"],
    ["Split", "Split Data", "Split Rows, 0,8, Randomized split décoché"],
    ["Entraînement", "Linear Regression + Train Model", "Ordinary Least Squares, label PJME_MW"],
    ["Prédiction / évaluation", "Score Model + Evaluate Model", "Sur les 20 % de test"],
], [3.4 * cm, 4.4 * cm, W - 7.8 * cm])
img("16a_designer_pipeline_cleaning.png", "Pipeline Designer (1/2) : données, nettoyage, feature engineering", max_h=10 * cm)
img("16b_designer_pipeline_training.png", "Pipeline Designer (2/2) : sélection, split, entraînement, scoring, évaluation", max_h=10 * cm)
choices([
    "<b>Clean Missing Data en filet de sécurité</b> : le fichier ne contient aucune valeur vide ; le module protège contre de futurs fichiers incomplets.",
    "<b>Remove Duplicate Rows sur Datetime uniquement</b> : les 4 doublons (changement d'heure d'automne) ont le même horodatage "
    "mais des valeurs différentes ; une comparaison sur toutes les colonnes ne les détecterait pas.",
    "<b>Tri par date dans le script Python</b> puis <b>Randomized split décoché</b> : Split Data prend alors les 80 % les plus "
    "anciens pour l'entraînement et les 20 % les plus récents pour le test (split chronologique, sans fuite d'information).",
    "<b>Datetime retiré</b> avant l'entraînement : l'algorithme ne peut pas utiliser une date ; son information est portée par les 6 variables temporelles.",
    "<b>Le cluster est choisi à la soumission</b> (Configure &amp; Submit) ; « Continue on step failure » décoché pour arrêter le pipeline dès une erreur et économiser du calcul.",
])

H1("7. Entraînement et évaluation du modèle")
img("18a_run_completed_cleaning.png", "Exécution terminée (1/2) : tous les modules en succès", max_h=9 * cm)
img("18b_run_completed_training.png", "Exécution terminée (2/2) : split, entraînement, scoring et évaluation en succès", max_h=9 * cm)
H2("Vérification de la chronologie du split")
img("17a_split_train.png", "Sortie train : 116 290 lignes, débute le 01/01/2002 à 01:00 (données triées)", max_h=9 * cm)
img("17b_split_test.png", "Sortie test : 29 072 lignes, débute le 09/04/2015 à 14:00 (année 2015, jour 99)", max_h=9 * cm)
bullets(["116 290 + 29 072 = 145 362 lignes = 145 366 lignes brutes - 4 doublons ; 116 290 / 145 362 = 80,0 %.",
         "Le test commence après la fin du train : la séparation respecte bien la chronologie."])
H2("Résultats d'Evaluate Model")
img("19_evaluate_model.png", "Métriques sur les 20 % de test", max_h=5 * cm)
table([
    ["Métrique", "Valeur", "Lecture"],
    ["Mean Absolute Error", "4 678 MW", "≈ 15 % de la consommation moyenne"],
    ["Root Mean Squared Error", "5 744 MW", "Les fortes erreurs (pics) pèsent davantage"],
    ["Relative Squared Error", "0,78", "Coefficient de détermination R² ≈ 0,22"],
    ["Relative Absolute Error", "0,93", "Seulement ≈ 7 % meilleur que la prédiction de la moyenne"],
], [4.5 * cm, 3 * cm, W - 7.5 * cm])
H2("Limites du modèle")
bullets(["<b>Variables temporelles numériques sans encodage one-hot</b> : la régression linéaire n'apprend qu'une pente par variable ; "
         "elle ne peut pas représenter le creux nocturne, le pic de fin d'après-midi ni le double pic été/hiver.",
         "<b>Aucune variable de retard</b> (consommation de la veille, de la semaine précédente) : c'est pourtant l'information la plus prédictive.",
         "<b>Pas de données météo ni de jours fériés</b> : les pics liés aux températures ne peuvent pas être anticipés.",
         "<b>Améliorations</b> : ajouter lag24 et lag168 dans le script Python, encoder les variables temporelles, "
         "ou utiliser Boosted Decision Tree Regression, adapté à ces variables sans encodage."])
choices([
    "<b>Régression linéaire</b> retenue pour rester cohérent avec l'analyse ; le pipeline est complet et fonctionnel, "
    "le modèle constitue une première version.",
    "<b>Changement de machine</b> : la file d'attente restait bloquée faute de quota disponible sur l'abonnement partagé ; "
    "le pipeline a été relancé sur un cluster <b>Standard_D2_v2</b> (2 vCPU, 7 Go), suffisant pour ce volume de données.",
])
img("14b_compute_cluster_d2.png", "Cluster utilisé pour l'exécution : Standard_D2_v2, min 0 / max 1 nœud, 120 s avant réduction", max_h=10 * cm)
story.append(PageBreak())

H1("8. Enregistrement du modèle et pipeline d'inférence")
img("20_model_registered.png", "Modèle forecastingmodelv1 (version 1) enregistré depuis la sortie de Train Model", max_h=10 * cm)
img("22_inference_pipeline_final.png", "Pipeline d'inférence temps réel après nettoyage", max_h=14 * cm)
img("23c_inference_scored_dataset.png", "Exécution du pipeline d'inférence : 145 362 lignes prédites (colonne Scored Labels)", max_h=12 * cm)
choices([
    "<b>Type de modèle « Unspecified / CUSTOM »</b> : un modèle entraîné dans Designer a son propre format interne (non MLflow).",
    "Designer a remplacé <b>Linear Regression + Train Model</b> par le modèle entraîné, et <b>Clean Missing Data</b> par "
    "<b>Apply Transformation</b> (réapplique la règle apprise à l'entraînement) ; Summarize Data et Split Data ont été retirés.",
    "<b>Evaluate Model supprimé</b> : il compare les prédictions aux valeurs réelles, inconnues en production.",
    "<b>PJME_MW retiré de Select Columns</b> : la consommation est ce que l'on cherche à prédire, elle n'est pas présente dans "
    "les données d'inférence ; Score Model ajoute la colonne de prédiction (Scored Labels).",
    "<b>Pas de déploiement d'endpoint</b> : non requis (validé avec le formateur) ; un endpoint consomme des crédits en continu. "
    "Le pipeline d'inférence a été exécuté avec succès pour prouver qu'il fonctionne.",
    "<b>Prédictions linéaires dans la journée</b> : Scored Labels augmente de ~458 MW par heure, car la régression linéaire "
    "apprend une seule pente pour Hour (voir Limites du modèle).",
])

# ------------------------------------------------------------------ Sécurité
H1("9. Sécurité et RGPD")
bullets(["Toutes les ressources en <b>North Europe</b> (données dans l'Union européenne).",
         "Conteneurs privés, accès anonyme désactivé, HTTPS obligatoire, TLS 1.2.",
         "Aucune clé dans le code ni dans les captures ; clés stockées chiffrées par Data Factory et Azure ML.",
         "Traçabilité : données brutes non modifiées et horodatées, vérification de cohérence, historique des exécutions, suppression réversible 7 jours.",
         "Données de consommation agrégées : aucune donnée personnelle.",
         "Coûts : cluster à 0 nœud au repos, pas d'instance de calcul, redondance LRS."])


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Arial", 8)
    canvas.setFillColor(GREY)
    canvas.drawString(2 * cm, 1.2 * cm, "Prévision de la consommation électrique — pipeline Azure")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"{doc.page}")
    canvas.restoreState()


doc = Doc(str(OUT), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm, bottomMargin=2 * cm,
          title="Prévision de la consommation électrique — pipeline Azure", author="Ismail DAKHLANI")
doc.multiBuild(story, onLaterPages=footer)
print("PDF :", OUT)
