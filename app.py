import sqlite3
import urllib.parse
import urllib.request
import secrets
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st


# ======================================================
# CONFIG
# ======================================================

APP_TITLE = "STIN OPERATING SYSTEM"
DB_PATH = Path("stin_crm.db")
try:
    ADMIN_PASSWORD = st.secrets["ADMIN_PASSWORD"]
    TELEGRAM_BOT_TOKEN = st.secrets["TELEGRAM_BOT_TOKEN"]
    TELEGRAM_CHAT_ID = str(st.secrets["TELEGRAM_CHAT_ID"])
except Exception:
    ADMIN_PASSWORD = ""
    TELEGRAM_BOT_TOKEN = ""
    TELEGRAM_CHAT_ID = ""

SERVICES = [
    "Analyse de données",
    "Rédaction de rapports/projets",
    "Coaching",
    "Consultation projet",
    "Formation",
    "Webinaire",
    "Autre prestation intellectuelle",
]

URGENCES = ["Faible", "Moyenne", "Élevée", "Très élevée"]

STATUTS_DEMANDE = ["Nouvelle", "En discussion", "Acceptée", "Perdue"]

STATUTS_PROJET = ["En cours", "Suspendu", "Terminé"]

STATUTS_PHASE = ["En attente", "Active", "Terminée", "Validée"]

STATUTS_PLANNING = ["À faire", "Terminé", "Reporté"]

PRIORITES = ["Basse", "Moyenne", "Haute", "Urgente", "Absolue"]

TYPES_PROJET = ["Une phase", "Plusieurs phases"]

PAYS_INDICATIFS = {
    "Afghanistan": "93",
    "Afrique du Sud": "27",
    "Albanie": "355",
    "Algérie": "213",
    "Allemagne": "49",
    "Andorre": "376",
    "Angola": "244",
    "Arabie saoudite": "966",
    "Argentine": "54",
    "Arménie": "374",
    "Australie": "61",
    "Autriche": "43",
    "Azerbaïdjan": "994",
    "Bahamas": "1",
    "Bahreïn": "973",
    "Bangladesh": "880",
    "Belgique": "32",
    "Bénin": "229",
    "Bhoutan": "975",
    "Bolivie": "591",
    "Bosnie-Herzégovine": "387",
    "Botswana": "267",
    "Brésil": "55",
    "Bulgarie": "359",
    "Burkina Faso": "226",
    "Burundi": "257",
    "Cambodge": "855",
    "Cameroun": "237",
    "Canada": "1",
    "Cap-Vert": "238",
    "Chili": "56",
    "Chine": "86",
    "Chypre": "357",
    "Colombie": "57",
    "Comores": "269",
    "Congo": "242",
    "Congo RDC": "243",
    "Corée du Sud": "82",
    "Costa Rica": "506",
    "Côte d’Ivoire": "225",
    "Croatie": "385",
    "Danemark": "45",
    "Djibouti": "253",
    "Égypte": "20",
    "Émirats arabes unis": "971",
    "Équateur": "593",
    "Espagne": "34",
    "Estonie": "372",
    "États-Unis": "1",
    "Éthiopie": "251",
    "Finlande": "358",
    "France": "33",
    "Gabon": "241",
    "Gambie": "220",
    "Géorgie": "995",
    "Ghana": "233",
    "Grèce": "30",
    "Guinée": "224",
    "Guinée-Bissau": "245",
    "Guinée équatoriale": "240",
    "Haïti": "509",
    "Inde": "91",
    "Indonésie": "62",
    "Irak": "964",
    "Iran": "98",
    "Irlande": "353",
    "Islande": "354",
    "Israël": "972",
    "Italie": "39",
    "Japon": "81",
    "Jordanie": "962",
    "Kazakhstan": "7",
    "Kenya": "254",
    "Koweït": "965",
    "Laos": "856",
    "Liban": "961",
    "Libéria": "231",
    "Libye": "218",
    "Luxembourg": "352",
    "Madagascar": "261",
    "Malaisie": "60",
    "Malawi": "265",
    "Mali": "223",
    "Maroc": "212",
    "Maurice": "230",
    "Mauritanie": "222",
    "Mexique": "52",
    "Moldavie": "373",
    "Monaco": "377",
    "Mongolie": "976",
    "Monténégro": "382",
    "Mozambique": "258",
    "Namibie": "264",
    "Népal": "977",
    "Niger": "227",
    "Nigéria": "234",
    "Norvège": "47",
    "Nouvelle-Zélande": "64",
    "Oman": "968",
    "Ouganda": "256",
    "Pakistan": "92",
    "Palestine": "970",
    "Panama": "507",
    "Paraguay": "595",
    "Pays-Bas": "31",
    "Pérou": "51",
    "Philippines": "63",
    "Pologne": "48",
    "Portugal": "351",
    "Qatar": "974",
    "République centrafricaine": "236",
    "République dominicaine": "1",
    "République tchèque": "420",
    "Roumanie": "40",
    "Royaume-Uni": "44",
    "Russie": "7",
    "Rwanda": "250",
    "Sénégal": "221",
    "Serbie": "381",
    "Seychelles": "248",
    "Sierra Leone": "232",
    "Singapour": "65",
    "Slovaquie": "421",
    "Slovénie": "386",
    "Somalie": "252",
    "Soudan": "249",
    "Soudan du Sud": "211",
    "Sri Lanka": "94",
    "Suède": "46",
    "Suisse": "41",
    "Syrie": "963",
    "Tanzanie": "255",
    "Tchad": "235",
    "Thaïlande": "66",
    "Togo": "228",
    "Tunisie": "216",
    "Turquie": "90",
    "Ukraine": "380",
    "Uruguay": "598",
    "Venezuela": "58",
    "Viêt Nam": "84",
    "Yémen": "967",
    "Zambie": "260",
    "Zimbabwe": "263",
    "Autre": "",
}

PROFILS_CLIENT = [
    "Étudiant",
    "Chercheur",
    "Enseignant",
    "Consultant",
    "Entrepreneur",
    "Commercial",
    "Professionnel santé",
    "Agent ONG",
    "Cadre administratif",
    "Institution publique",
    "Entreprise privée",
    "Autre",
]

DOMAINES_CLIENT = [
    "Santé",
    "Agriculture",
    "Économie",
    "Sociologie",
    "Éducation",
    "Environnement",
    "Data / Statistiques",
    "Intelligence artificielle",
    "Gestion de projet",
    "Commerce / Marketing",
    "Finance",
    "Développement international",
    "Sciences sociales",
    "Technologie",
    "Autre",
]


# ======================================================
# STYLE
# ======================================================

def inject_css(public=False):
    sidebar_css = "" if public else """
    [data-testid="stSidebar"] {
        background: #0f172a;
    }

    [data-testid="stSidebar"] * {
        color: white !important;
    }
    """

    st.markdown(
        f"""
        <style>
        .block-container {{
            max-width: 1220px;
            padding-top: 1.4rem;
            padding-bottom: 2rem;
        }}

        {sidebar_css}

        .main-title {{
            font-size: 40px;
            font-weight: 900;
            color: #111827;
            letter-spacing: -1px;
            margin-bottom: 0;
        }}

        .subtitle {{
            color: #6b7280;
            font-size: 16px;
            margin-bottom: 26px;
        }}

        .hero {{
            background: linear-gradient(135deg, #0f172a, #1d4ed8);
            color: white;
            padding: 42px;
            border-radius: 26px;
            margin-bottom: 26px;
        }}

        .hero h1 {{
            color: white;
            font-size: 42px;
            margin: 0 0 12px 0;
        }}

        .hero p {{
            color: #dbeafe;
            font-size: 18px;
        }}

        .alert-red {{
            background: #fee2e2;
            color: #991b1b;
            padding: 14px;
            border-radius: 14px;
            font-weight: 800;
            margin-bottom: 10px;
        }}

        .alert-orange {{
            background: #ffedd5;
            color: #9a3412;
            padding: 14px;
            border-radius: 14px;
            font-weight: 800;
            margin-bottom: 10px;
        }}

        .alert-blue {{
            background: #dbeafe;
            color: #1e40af;
            padding: 14px;
            border-radius: 14px;
            font-weight: 800;
            margin-bottom: 10px;
        }}

        .alert-green {{
            background: #dcfce7;
            color: #166534;
            padding: 14px;
            border-radius: 14px;
            font-weight: 800;
            margin-bottom: 10px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def header():
    st.markdown(f'<div class="main-title">{APP_TITLE}</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtitle">Demandes → projets → phases → planning → paiements.</div>',
        unsafe_allow_html=True,
    )
# ======================================================
# DATABASE
# ======================================================

def get_connection():
    return sqlite3.connect(DB_PATH)


def execute_query(query, params=None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(query, params or [])
    conn.commit()
    conn.close()


def fetch_df(query, params=None):
    conn = get_connection()
    df = pd.read_sql_query(query, conn, params=params or [])
    conn.close()
    return df


def table_columns(table):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(f"PRAGMA table_info({table})")
    cols = [row[1] for row in cur.fetchall()]
    conn.close()
    return cols


def add_column_if_missing(table, column, column_type):
    if column not in table_columns(table):
        execute_query(f"ALTER TABLE {table} ADD COLUMN {column} {column_type}")


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # ==================================================
    # DEMANDES
    # ==================================================

    cur.execute("""
        CREATE TABLE IF NOT EXISTS demandes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date_creation TEXT NOT NULL,
            client_nom TEXT NOT NULL,
            pays TEXT,
            whatsapp TEXT,
            email TEXT,
            profil_client TEXT,
            domaine_client TEXT,
            organisme TEXT,
            service TEXT,
            besoin TEXT,
            urgence TEXT,
            statut TEXT DEFAULT 'Nouvelle',
            notes TEXT
        )
    """)

    # ==================================================
    # PROJETS
    # ==================================================

    cur.execute("""
        CREATE TABLE IF NOT EXISTS projets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            demande_id INTEGER,
            client_nom TEXT NOT NULL,
            contact TEXT,
            description TEXT,
            type_projet TEXT,
            deadline TEXT,
            statut TEXT DEFAULT 'En cours',
            priorite TEXT DEFAULT 'Moyenne',
            montant_total REAL DEFAULT 0,
            montant_paye REAL DEFAULT 0,
            montant_restant REAL DEFAULT 0,
            notes TEXT,
            token_client TEXT
        )
    """)

    # ==================================================
    # PHASES
    # ==================================================

    cur.execute("""
        CREATE TABLE IF NOT EXISTS phases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            projet_id INTEGER NOT NULL,
            ordre INTEGER DEFAULT 1,
            nom_phase TEXT NOT NULL,
            duree_estimee INTEGER DEFAULT 60,
            duree_restante INTEGER DEFAULT 60,
            statut TEXT DEFAULT 'En attente',
            notes TEXT
        )
    """)

    # ==================================================
    # PLANNING
    # ==================================================

    cur.execute("""
        CREATE TABLE IF NOT EXISTS planning (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date_tache TEXT NOT NULL,
            heure_debut INTEGER NOT NULL,
            heure_fin INTEGER NOT NULL,
            source_type TEXT,
            source_id INTEGER,
            titre TEXT NOT NULL,
            priorite TEXT DEFAULT 'Moyenne',
            statut TEXT DEFAULT 'À faire',
            notes TEXT
        )
    """)

    # ==================================================
    # PAIEMENTS
    # ==================================================

    cur.execute("""
        CREATE TABLE IF NOT EXISTS paiements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            projet_id INTEGER NOT NULL,
            type_paiement TEXT,
            montant_attendu REAL DEFAULT 0,
            montant_paye REAL DEFAULT 0,
            statut TEXT DEFAULT 'Non payé',
            date_paiement TEXT,
            note TEXT
        )
    """)

    conn.commit()
    conn.close()

    # ==================================================
    # SECURITE COLONNES
    # ==================================================

    for col, typ in [
        ("contact", "TEXT"),
        ("type_projet", "TEXT"),
        ("montant_paye", "REAL DEFAULT 0"),
        ("montant_restant", "REAL DEFAULT 0"),
        ("token_client", "TEXT"),
    ]:
        add_column_if_missing("projets", col, typ)

    for col, typ in [
        ("profil_client", "TEXT"),
        ("domaine_client", "TEXT"),
        ("organisme", "TEXT"),
    ]:
        add_column_if_missing("demandes", col, typ)

    for col, typ in [
        ("source_type", "TEXT"),
        ("source_id", "INTEGER"),
    ]:
        add_column_if_missing("planning", col, typ)

    # ==================================================
    # GENERATION TOKENS CLIENTS EXISTANTS
    # ==================================================

    projets_sans_token = fetch_df(
        """
        SELECT id FROM projets
        WHERE token_client IS NULL
        OR token_client=''
        """
    )

    for _, row in projets_sans_token.iterrows():
        execute_query(
            """
            UPDATE projets
            SET token_client=?
            WHERE id=?
            """,
            [
                generer_token_client(),
                int(row["id"])
            ]
        )
# ======================================================
# LOGIQUE
# ======================================================

def nettoyer_numero(phone):
    return (
        str(phone or "")
        .strip()
        .replace("+", "")
        .replace(" ", "")
        .replace("-", "")
        .replace(".", "")
        .replace("(", "")
        .replace(")", "")
    )


def build_whatsapp_link(phone, message, pays=""):
    phone = nettoyer_numero(phone)
    indicatif = PAYS_INDICATIFS.get(str(pays or ""), "")

    if indicatif and phone and not phone.startswith(indicatif):
        phone = indicatif + phone

    encoded = urllib.parse.quote(message)

    if phone:
        return f"https://wa.me/{phone}?text={encoded}"

    return f"https://wa.me/?text={encoded}"


def message_discussion(row):
    nom = row.get("client_nom", "")
    service = row.get("service", "votre demande")
    return (
        f"Bonjour {nom}, merci pour votre demande concernant {service}. "
        "Je reviens vers vous pour mieux comprendre votre besoin et voir la meilleure façon de vous accompagner."
    )


def format_money(value):
    try:
        return f"{float(value):,.0f} FCFA".replace(",", " ")
    except Exception:
        return "0 FCFA"

def generer_token_client():
    return secrets.token_urlsafe(16)


def heures_disponibles(jour):
    weekday = jour.weekday()

    # Lundi à jeudi : 9h-17h30, pause 14h-15h
    if weekday in [0, 1, 2, 3]:
        return [9, 10, 11, 12, 13, 15, 16, 17]

    # Vendredi : 8h-12h
    if weekday == 4:
        return [8, 9, 10, 11]

    # Samedi et dimanche : 10h-18h, pause 14h-15h
    return [10, 11, 12, 13, 15, 16, 17]


def debut_semaine(d=None):
    d = d or date.today()
    return d - timedelta(days=d.weekday())


def ordre_priorite_sql():
    return """
        CASE priorite
            WHEN 'Absolue' THEN 1
            WHEN 'Urgente' THEN 2
            WHEN 'Haute' THEN 3
            WHEN 'Moyenne' THEN 4
            ELSE 5
        END
    """


def prochain_creneau_libre(jour, heure_preferee=None):
    maintenant = datetime.now()
    aujourd_hui = date.today()

    for offset in range(0, 45):
        current = jour + timedelta(days=offset)

        heures = heures_disponibles(current)

        # Si on planifie aujourd'hui, ignorer les heures déjà passées
        if current == aujourd_hui:
            heure_actuelle = maintenant.hour

            if maintenant.minute > 0:
                heure_actuelle += 1

            heures = [h for h in heures if h >= heure_actuelle]

        # Si aucune heure restante aujourd'hui, passer au jour suivant
        if not heures:
            continue

        if heure_preferee and heure_preferee in heures:
            heures = [heure_preferee] + [h for h in heures if h != heure_preferee]

        planning = fetch_df(
            """
            SELECT heure_debut FROM planning
            WHERE date_tache=?
            AND statut!='Terminé'
            """,
            [current.isoformat()],
        )

        occupees = []
        if not planning.empty:
            occupees = planning["heure_debut"].fillna(9).astype(int).tolist()

        for h in heures:
            if h not in occupees:
                return current, h

    # Sécurité finale
    demain = aujourd_hui + timedelta(days=1)
    return demain, heures_disponibles(demain)[0]

def charge_jour(jour):
    planning = fetch_df(
        """
        SELECT heure_debut
        FROM planning
        WHERE date_tache=?
        AND statut!='Terminé'
        """,
        [jour.isoformat()],
    )

    charge = 0 if planning.empty else len(planning)
    capacite = len(heures_disponibles(jour))
    reste = max(0, capacite - charge)

    return {
        "jour": jour,
        "charge": charge,
        "capacite": capacite,
        "reste": reste,
    }

def analyser_surcharge(jours_a_analyser=14):
    today = date.today()
    alertes = []

    projets = fetch_df(
        """
        SELECT *
        FROM projets
        WHERE statut='En cours'
        ORDER BY deadline ASC
        """
    )

    if projets.empty:
        return alertes

    for _, projet in projets.iterrows():
        deadline = date.fromisoformat(projet["deadline"])
        fin_interne = deadline - timedelta(days=1)

        phases = fetch_df(
            """
            SELECT * FROM phases
            WHERE projet_id=?
            AND statut IN ('Active', 'En attente')
            """,
            [int(projet["id"])],
        )

        if phases.empty:
            continue

        heures_necessaires = 0
        phase_ids = []

        for _, ph in phases.iterrows():
            phase_ids.append(int(ph["id"]))
            minutes = int(ph["duree_restante"] or ph["duree_estimee"] or 60)
            heures_necessaires += max(1, round(minutes / 60))

        capacite_disponible = 0
        cursor = today

        while cursor <= fin_interne:
            capacite_disponible += charge_jour(cursor)["reste"]

            placeholders = ",".join(["?"] * len(phase_ids))

            deja_planifie = fetch_df(
                f"""
                SELECT heure_debut
                FROM planning
                WHERE date_tache=?
                AND source_type='Phase'
                AND source_id IN ({placeholders})
                AND statut!='Terminé'
                """,
                [cursor.isoformat()] + phase_ids,
            )

            if not deja_planifie.empty:
                capacite_disponible += len(deja_planifie)

            cursor += timedelta(days=1)

        if heures_necessaires > capacite_disponible:
            alertes.append(
                {
                    "niveau": "critique",
                    "projet": projet["client_nom"],
                    "message": (
                        f"Deadline difficile/impossible : "
                        f"{heures_necessaires}h nécessaires, "
                        f"{capacite_disponible}h disponibles avant le {deadline.strftime('%d/%m/%Y')}."
                    ),
                    "recommandation": "Repousser la deadline ou chercher une assistance."
                }
            )

        elif capacite_disponible > 0 and heures_necessaires >= capacite_disponible * 0.8:
            alertes.append(
                {
                    "niveau": "attention",
                    "projet": projet["client_nom"],
                    "message": (
                        f"Charge élevée : "
                        f"{heures_necessaires}h nécessaires pour "
                        f"{capacite_disponible}h disponibles."
                    ),
                    "recommandation": "Éviter d’ajouter de nouvelles tâches avant cette deadline."
                }
            )

    return alertes

def supprimer_planning_source(source_type, source_id):
    execute_query(
        """
        DELETE FROM planning
        WHERE source_type=?
        AND source_id=?
        AND statut NOT IN ('Terminé', 'Reporté')
        """,
        [source_type, int(source_id)],
    )


def creer_paiements_projet(projet_id):
    projet = fetch_df("SELECT * FROM projets WHERE id=?", [int(projet_id)])

    if projet.empty:
        return

    row = projet.iloc[0]
    montant = float(row["montant_total"] or 0)

    exist = fetch_df(
        "SELECT id FROM paiements WHERE projet_id=?",
        [int(projet_id)],
    )

    if not exist.empty:
        return

    if row["type_projet"] == "Une phase":
        execute_query(
            """
            INSERT INTO paiements (
                projet_id, type_paiement, montant_attendu, montant_paye, statut
            ) VALUES (?, ?, ?, ?, ?)
            """,
            [int(projet_id), "Total", montant, 0, "Non payé"],
        )
    else:
        execute_query(
            """
            INSERT INTO paiements (
                projet_id, type_paiement, montant_attendu, montant_paye, statut
            ) VALUES (?, ?, ?, ?, ?)
            """,
            [int(projet_id), "Acompte", montant / 2, 0, "Non payé"],
        )

        execute_query(
            """
            INSERT INTO paiements (
                projet_id, type_paiement, montant_attendu, montant_paye, statut
            ) VALUES (?, ?, ?, ?, ?)
            """,
            [int(projet_id), "Solde", montant / 2, 0, "Non payé"],
        )


def recalculer_paiement_projet(projet_id):
    projet = fetch_df(
        """
        SELECT montant_total
        FROM projets
        WHERE id=?
        """,
        [int(projet_id)],
    )

    if projet.empty:
        return

    montant_total = float(projet.iloc[0]["montant_total"] or 0)

    paiements = fetch_df(
        """
        SELECT SUM(montant_paye) AS paye
        FROM paiements
        WHERE projet_id=?
        """,
        [int(projet_id)],
    )

    paye = float(paiements.iloc[0]["paye"] or 0)
    restant = max(0, montant_total - paye)

    execute_query(
        """
        UPDATE projets
        SET montant_paye=?, montant_restant=?
        WHERE id=?
        """,
        [paye, restant, int(projet_id)],
    )


def phase_active_du_projet(projet_id):
    phases = fetch_df(
        """
        SELECT * FROM phases
        WHERE projet_id=?
        AND statut IN ('Active', 'En attente')
        ORDER BY ordre ASC
        """,
        [int(projet_id)],
    )

    if phases.empty:
        return None

    active = phases[phases["statut"] == "Active"]

    if not active.empty:
        return active.iloc[0]

    first = phases.iloc[0]
    execute_query(
        "UPDATE phases SET statut='Active' WHERE id=?",
        [int(first["id"])],
    )

    return fetch_df("SELECT * FROM phases WHERE id=?", [int(first["id"])]).iloc[0]


def planifier_phase(phase, projet):
    supprimer_planning_source("Phase", int(phase["id"]))

    if projet["statut"] != "En cours":
        return

    deadline = date.fromisoformat(projet["deadline"])
    fin_interne = deadline - timedelta(days=1)
    today = date.today()

    minutes_restantes = int(phase["duree_restante"] or phase["duree_estimee"] or 60)
    heures_restantes = max(1, round(minutes_restantes / 60))

    jours = []
    cursor = today

    while cursor <= fin_interne:
        jours.append(cursor)
        cursor += timedelta(days=1)

    if not jours:
        jours = [today]

    for _ in range(heures_restantes):
        jours_possibles = []

        for j in jours:
            info = charge_jour(j)

            if info["reste"] > 0:
                jours_possibles.append(info)

        if jours_possibles:
            meilleur_jour = sorted(
                jours_possibles,
                key=lambda x: (x["charge"], x["jour"])
            )[0]["jour"]

            best_day, best_hour = prochain_creneau_libre(meilleur_jour)

        else:
            best_day, best_hour = prochain_creneau_libre(today)

        priorite = projet["priorite"] or "Moyenne"

        if best_day >= fin_interne:
            priorite = "Absolue"

        execute_query(
            """
            INSERT INTO planning (
                date_tache, heure_debut, heure_fin, source_type, source_id,
                titre, priorite, statut, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                best_day.isoformat(),
                best_hour,
                best_hour + 1,
                "Phase",
                int(phase["id"]),
                f"{projet['client_nom']} — {phase['nom_phase']}",
                priorite,
                "À faire",
                f"Projet #{int(projet['id'])}",
            ],
        )


def generer_planning():
    # Les demandes ne créent plus de tâches horaires.
    # Elles sont seulement comptées dans Aujourd'hui.

    projets = fetch_df(
        """
        SELECT * FROM projets
        WHERE statut='En cours'
        """
    )

    for _, projet in projets.iterrows():
        phase = phase_active_du_projet(int(projet["id"]))
        if phase is not None:
            planifier_phase(phase, projet)

    projets_finances = fetch_df(
        """
        SELECT * FROM projets
        WHERE statut='Terminé'
        AND montant_restant > 0
        """
    )

    for _, row in projets_finances.iterrows():
        exist = fetch_df(
            """
            SELECT id FROM planning
            WHERE source_type='Paiement'
            AND source_id=?
            AND statut!='Terminé'
            """,
            [int(row["id"])],
        )

        if exist.empty:
            jour, heure = prochain_creneau_libre(date.today(), 16)
            execute_query(
                """
                INSERT INTO planning (
                    date_tache, heure_debut, heure_fin, source_type, source_id,
                    titre, priorite, statut, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    jour.isoformat(),
                    heure,
                    heure + 1,
                    "Paiement",
                    int(row["id"]),
                    f"Relancer paiement — {row['client_nom']}",
                    "Haute",
                    "À faire",
                    "Solde projet terminé",
                ],
            )


# ======================================================
# AUTHENTIFICATION
# ======================================================

def check_admin_access():
    if "admin_ok" not in st.session_state:
        st.session_state.admin_ok = False

    if st.session_state.admin_ok:
        return True

    inject_css(public=True)
    st.title("Connexion STIN")
    password = st.text_input("Mot de passe", type="password")

    if st.button("Entrer"):
        if password == ADMIN_PASSWORD:
            st.session_state.admin_ok = True
            st.rerun()
        else:
            st.error("Mot de passe incorrect.")

    return False


# ================
# ======================================================
# PAGE FORMULAIRE PUBLIC
# ======================================================

def page_formulaire_public():
    inject_css(public=True)

    st.markdown(
        """
        <div class="hero">
            <h1>STIN CONSULT</h1>
            <p>
                Analyse de données, rapports, accompagnement projet,
                formation et conseil.
                Décrivez votre besoin en quelques minutes :
                nous vous recontactons avec une réponse structurée.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Demande d’accompagnement")

    st.caption(
        "Merci de renseigner les informations nécessaires pour mieux "
        "comprendre votre profil, votre domaine et votre besoin."
    )

    with st.form("formulaire_client"):

        st.subheader("1. Informations personnelles")

        col1, col2 = st.columns(2)

        with col1:
            client_nom = st.text_input("Nom et prénom *")
            email = st.text_input("Email")

        with col2:
            pays = st.selectbox(
                "Pays *",
                list(PAYS_INDICATIFS.keys())
            )

            whatsapp = st.text_input(
                "WhatsApp *",
                placeholder="Numéro sans indicatif"
            )

        st.subheader("2. Profil et contexte")

        col3, col4, col5 = st.columns(3)

        with col3:
            profil_client = st.selectbox(
                "Votre profil",
                PROFILS_CLIENT
            )

        with col4:
            domaine_client = st.selectbox(
                "Votre domaine",
                DOMAINES_CLIENT
            )

        with col5:
            organisme = st.text_input(
                "Organisme / Université / Entreprise"
            )

        st.subheader("3. Besoin demandé")

        col6, col7 = st.columns(2)

        with col6:
            service = st.selectbox(
                "Service souhaité",
                SERVICES
            )

        with col7:
            urgence = st.selectbox(
                "Niveau d’urgence",
                URGENCES
            )

        besoin = st.text_area(
            "Expliquez votre besoin *",
            height=160,
            placeholder=(
                "Exemple : J’ai un fichier Excel à nettoyer, "
                "analyser et transformer en tableau de bord "
                "avec graphiques et recommandations."
            )
        )

        notes = st.text_area(
            "Informations complémentaires",
            height=90,
            placeholder=(
                "Deadline souhaitée, format attendu, budget indicatif, "
                "contraintes particulières..."
            )
        )

        submitted = st.form_submit_button(
            "Envoyer ma demande"
        )

    if submitted:

        # ----------------------------------------------
        # Vérification des champs obligatoires
        # ----------------------------------------------

        if (
            not client_nom.strip()
            or not whatsapp.strip()
            or not besoin.strip()
        ):
            st.error(
                "Merci de remplir le nom, WhatsApp et le besoin."
            )
            return

        # ----------------------------------------------
        # Enregistrement SQLite
        # ----------------------------------------------

        execute_query(
            """
            INSERT INTO demandes (
                date_creation,
                client_nom,
                pays,
                whatsapp,
                email,
                profil_client,
                domaine_client,
                organisme,
                service,
                besoin,
                urgence,
                statut,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                datetime.now().isoformat(timespec="seconds"),
                client_nom.strip(),
                pays,
                whatsapp.strip(),
                email.strip(),
                profil_client,
                domaine_client,
                organisme.strip(),
                service,
                besoin.strip(),
                urgence,
                "Nouvelle",
                notes.strip(),
            ],
        )

        # ----------------------------------------------
        # Notification Telegram
        # ----------------------------------------------

        try:
            if TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID:

                indicatif = PAYS_INDICATIFS.get(pays, "")

                numero = nettoyer_numero(whatsapp)

                if indicatif and numero and not numero.startswith(indicatif):
                    numero = indicatif + numero

                whatsapp_affiche = (
                    f"+{numero}" if numero else "Non renseigné"
                )

                message_telegram = (
                    "🔔 NOUVELLE DEMANDE — STIN CONSULT\n\n"

                    f"👤 Client : {client_nom.strip()}\n"
                    f"🌍 Pays : {pays}\n"
                    f"📱 WhatsApp : {whatsapp_affiche}\n"
                    f"📧 Email : {email.strip() or 'Non renseigné'}\n"
                    f"🏢 Organisme : "
                    f"{organisme.strip() or 'Non renseigné'}\n\n"

                    f"👤 Profil : {profil_client}\n"
                    f"📚 Domaine : {domaine_client}\n"
                    f"🛠 Service : {service}\n"
                    f"⚡ Urgence : {urgence}\n\n"

                    "📝 BESOIN :\n"
                    f"{besoin.strip()}\n\n"

                    "ℹ️ INFORMATIONS COMPLÉMENTAIRES :\n"
                    f"{notes.strip() or 'Aucune'}"
                )

                telegram_url = (
                    "https://api.telegram.org/"
                    f"bot{TELEGRAM_BOT_TOKEN}/sendMessage"
                )

                telegram_data = urllib.parse.urlencode(
                    {
                        "chat_id": TELEGRAM_CHAT_ID,
                        "text": message_telegram,
                    }
                ).encode("utf-8")

                telegram_request = urllib.request.Request(
                    telegram_url,
                    data=telegram_data,
                    method="POST",
                )

                with urllib.request.urlopen(
                    telegram_request,
                    timeout=10
                ) as telegram_response:
                    telegram_response.read()

        except Exception as telegram_error:
            print(
                "Erreur notification Telegram :",
                telegram_error
            )

        # ----------------------------------------------
        # Confirmation pour le client
        # ----------------------------------------------

        st.success(
            "Votre demande a bien été envoyée. "
            "STIN CONSULT vous contactera prochainement."
        )

    st.divider()

    st.markdown(
        """
        <div class="alert-blue">
        Pourquoi ces informations ? Elles permettent de proposer
        une réponse adaptée à votre profil, votre domaine,
        votre délai et votre niveau de complexité.
        </div>
        """,
        unsafe_allow_html=True,
    )




# ======================================================
# PAGE AUJOURD'HUI
# ======================================================

def page_aujourdhui():
    header()
    st.title("Aujourd’hui")
    st.caption("Tâches du jour : projets, phases, paiements et actions reportées.")

    generer_planning()

    alertes = analyser_surcharge()

    for alerte in alertes:
        if alerte["niveau"] == "critique":
            st.markdown(
                f"""
                <div class="alert-red">
                🚨 {alerte['projet']} — {alerte['message']}<br>
                Recommandation : {alerte['recommandation']}
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"""
                <div class="alert-orange">
                ⚠️ {alerte['projet']} — {alerte['message']}<br>
                Conseil : {alerte['recommandation']}
                </div>
                """,
                unsafe_allow_html=True,
            )

    today = date.today().isoformat()

    demandes_nouvelles = fetch_df(
        """
        SELECT * FROM demandes
        WHERE statut='Nouvelle'
        ORDER BY id DESC
        """
    )

    actions = fetch_df(
        f"""
        SELECT * FROM planning
        WHERE date_tache=?
        AND statut!='Terminé'
        ORDER BY heure_debut ASC, {ordre_priorite_sql()}
        """,
        [today],
    )

    retard = fetch_df(
        f"""
        SELECT * FROM planning
        WHERE date_tache < ?
        AND statut!='Terminé'
        ORDER BY date_tache ASC, heure_debut ASC, {ordre_priorite_sql()}
        """,
        [today],
    )

    paiements = fetch_df(
        """
        SELECT * FROM projets
        WHERE statut='Terminé'
        AND montant_restant > 0
        ORDER BY montant_restant DESC
        """
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Nouvelles demandes", len(demandes_nouvelles))
    c2.metric("Tâches aujourd’hui", len(actions))
    c3.metric("Tâches en retard", len(retard))
    c4.metric("Paiements à relancer", len(paiements))

    if len(demandes_nouvelles) > 0:
        st.info(
            f"{len(demandes_nouvelles)} nouvelle(s) demande(s) à traiter dans le module Demandes."
        )

    st.divider()

    planning_du_jour = pd.concat([retard, actions], ignore_index=True)

    if planning_du_jour.empty:
        st.success("Aucune tâche opérationnelle aujourd’hui.")
        return

    top = planning_du_jour.iloc[0]

    st.markdown(
        f"""
        <div class="alert-blue">
            Priorité maintenant : {int(top['heure_debut']):02d}h-{int(top['heure_fin']):02d}h — {top['titre']}
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Planning du jour")

    affichage = planning_du_jour[
        [
            "id",
            "date_tache",
            "heure_debut",
            "heure_fin",
            "titre",
            "source_type",
            "priorite",
            "statut",
        ]
    ].copy()

    affichage.columns = [
        "ID",
        "Date",
        "Début",
        "Fin",
        "Action",
        "Origine",
        "Priorité",
        "Statut",
    ]

    affichage["Début"] = affichage["Début"].apply(lambda x: f"{int(x):02d}:00")
    affichage["Fin"] = affichage["Fin"].apply(lambda x: f"{int(x):02d}:00")

    st.dataframe(
        affichage,
        use_container_width=True,
        hide_index=True
    )

    st.divider()
    st.subheader("Terminer ou reporter une tâche")

    selected = st.selectbox(
        "Tâche",
        planning_du_jour["id"].tolist(),
        format_func=lambda x: planning_du_jour[
            planning_du_jour["id"] == x
        ].iloc[0]["titre"],
    )

    col1, col2 = st.columns(2)

    if col1.button("✅ Marquer terminé"):
        execute_query(
            "UPDATE planning SET statut='Terminé' WHERE id=?",
            [int(selected)],
        )

        st.success("Tâche terminée.")
        st.rerun()

    with col2:
        with st.form("report_action"):
            new_date = st.date_input(
                "Nouvelle date",
                value=date.today() + timedelta(days=1)
            )

            heures = heures_disponibles(new_date)

            new_hour = st.selectbox(
                "Nouvelle heure",
                heures,
                format_func=lambda h: f"{h:02d}:00"
            )

            submitted = st.form_submit_button("Reporter")

        if submitted:
            execute_query(
                """
                UPDATE planning
                SET date_tache=?, heure_debut=?, heure_fin=?, statut='Reporté'
                WHERE id=?
                """,
                [
                    new_date.isoformat(),
                    int(new_hour),
                    int(new_hour) + 1,
                    int(selected),
                ],
            )

            st.success("Tâche reportée.")
            st.rerun()


# ======================================================
# PAGE SEMAINE
# ======================================================

def page_semaine():
    header()
    st.title("Semaine")
    st.caption("Agenda hebdomadaire généré depuis les phases projet, paiements et reports.")

    generer_planning()

    date_reference = st.date_input(
        "Choisir la semaine à afficher",
        value=date.today()
    )

    start = debut_semaine(date_reference)
    end = start + timedelta(days=6)
    jours = [start + timedelta(days=i) for i in range(7)]

    st.caption(
        f"Semaine affichée : du {start.strftime('%d/%m/%Y')} au {end.strftime('%d/%m/%Y')}"
    )

    planning = fetch_df(
        f"""
        SELECT * FROM planning
        WHERE date_tache BETWEEN ? AND ?
        AND statut!='Terminé'
        ORDER BY date_tache ASC, heure_debut ASC, {ordre_priorite_sql()}
        """,
        [start.isoformat(), end.isoformat()],
    )

    c1, c2 = st.columns(2)
    c1.metric("Tâches planifiées", len(planning))
    c2.metric("Charge estimée", f"{len(planning)} h")

    st.divider()
    st.subheader("Vue agenda semaine")

    heures_semaine = [8, 9, 10, 11, 12, 13, 15, 16, 17]
    agenda = []

    for h in heures_semaine:
        ligne = {"Heure": f"{h:02d}:00"}

        for jour in jours:
            label = jour.strftime("%a %d/%m")
            heures_jour = heures_disponibles(jour)

            if h not in heures_jour:
                ligne[label] = "—"
                continue

            if planning.empty:
                ligne[label] = ""
                continue

            actions_case = planning[
                (planning["date_tache"] == jour.isoformat())
                & (planning["heure_debut"].astype(int) == h)
            ]

            if actions_case.empty:
                ligne[label] = ""
            else:
                ligne[label] = "\n\n".join(actions_case["titre"].tolist())

        agenda.append(ligne)

    st.dataframe(
        pd.DataFrame(agenda),
        use_container_width=True,
        hide_index=True,
    )

    st.divider()
    st.subheader("Résumé de charge")

    lignes = []

    for jour in jours:
        actions_jour = (
            planning[planning["date_tache"] == jour.isoformat()]
            if not planning.empty
            else pd.DataFrame()
        )

        charge = len(actions_jour)
        capacite = len(heures_disponibles(jour))

        if charge > capacite:
            statut = "Surchargé"
        elif charge > 0:
            statut = "OK"
        else:
            statut = "Libre"

        lignes.append(
            {
                "Jour": jour.strftime("%A %d/%m"),
                "Capacité": f"{capacite} h",
                "Charge": f"{charge} h",
                "Statut": statut,
            }
        )

    st.dataframe(
        pd.DataFrame(lignes),
        use_container_width=True,
        hide_index=True,
    )

    st.divider()
    st.subheader("Détail des tâches de la semaine")

    if planning.empty:
        st.info("Aucune tâche cette semaine.")
    else:
        detail = planning[
            [
                "date_tache",
                "heure_debut",
                "heure_fin",
                "titre",
                "source_type",
                "priorite",
                "statut",
            ]
        ].copy()

        detail.columns = [
            "Date",
            "Début",
            "Fin",
            "Tâche",
            "Origine",
            "Priorité",
            "Statut",
        ]

        detail["Début"] = detail["Début"].apply(lambda x: f"{int(x):02d}:00")
        detail["Fin"] = detail["Fin"].apply(lambda x: f"{int(x):02d}:00")

        st.dataframe(
            detail,
            use_container_width=True,
            hide_index=True
        )
# ======================================================
# PAGE DEMANDES
# ======================================================

def page_demandes():
    header()
    st.title("Demandes")
    st.caption("Demandes reçues, discussion client, historique.")

    st.subheader("Lien formulaire client")
    st.code("https://stin-operating-system-jzvusr7wbbsq78akcx24xw.streamlit.app/?public=1")

    st.divider()

    actives, historique = st.tabs(["Demandes actives", "Historique"])

    with actives:
        demandes = fetch_df(
            """
            SELECT * FROM demandes
            WHERE statut IN ('Nouvelle', 'En discussion', 'Acceptée')
            ORDER BY id DESC
            """
        )

        if demandes.empty:
            st.info("Aucune demande active.")

        else:
            affichage = demandes[
                [
                    "id",
                    "client_nom",
                    "pays",
                    "whatsapp",
                    "service",
                    "besoin",
                    "urgence",
                    "statut",
                ]
            ].copy()

            affichage.columns = [
                "ID",
                "Client",
                "Pays",
                "WhatsApp",
                "Service",
                "Besoin",
                "Urgence",
                "Statut",
            ]

            edited = st.data_editor(
                affichage,
                use_container_width=True,
                hide_index=True,
                num_rows="fixed",
                column_config={
                    "ID": st.column_config.NumberColumn(disabled=True),
                    "Pays": st.column_config.SelectboxColumn(options=list(PAYS_INDICATIFS.keys())),
                    "Service": st.column_config.SelectboxColumn(options=SERVICES),
                    "Urgence": st.column_config.SelectboxColumn(options=URGENCES),
                    "Statut": st.column_config.SelectboxColumn(options=STATUTS_DEMANDE),
                },
            )

            if st.button("💾 Enregistrer les demandes"):
                for _, row in edited.iterrows():
                    execute_query(
                        """
                        UPDATE demandes
                        SET client_nom=?, pays=?, whatsapp=?, service=?, besoin=?,
                            urgence=?, statut=?
                        WHERE id=?
                        """,
                        [
                            row["Client"],
                            row["Pays"],
                            row["WhatsApp"],
                            row["Service"],
                            row["Besoin"],
                            row["Urgence"],
                            row["Statut"],
                            int(row["ID"]),
                        ],
                    )

                st.success("Demandes mises à jour.")
                st.rerun()

            st.divider()
            st.subheader("Contacter un client")

            selected = st.selectbox(
                "Demande",
                demandes["id"].tolist(),
                format_func=lambda x: (
                    f"{demandes[demandes['id'] == x].iloc[0]['client_nom']} — "
                    f"{demandes[demandes['id'] == x].iloc[0]['service']}"
                ),
            )

            row = demandes[demandes["id"] == selected].iloc[0]
            msg = message_discussion(row)

            st.text_area(
                "Message WhatsApp à copier si besoin",
                msg,
                height=120
            )

            phone = nettoyer_numero(row["whatsapp"])
            indicatif = PAYS_INDICATIFS.get(str(row.get("pays", "") or ""), "")

            if indicatif and phone and not phone.startswith(indicatif):
                phone = indicatif + phone

            encoded = urllib.parse.quote(msg)

            c1, c2 = st.columns(2)

            with c1:
                st.link_button(
                    "Ouvrir WhatsApp Web avec message",
                    f"https://web.whatsapp.com/send?phone={phone}&text={encoded}"
                )

            with c2:
                st.link_button(
                    "Ouvrir WhatsApp App",
                    f"https://wa.me/{phone}?text={encoded}"
                )

    with historique:
        anciennes = fetch_df(
            """
            SELECT * FROM demandes
            WHERE statut IN ('Acceptée', 'Perdue')
            ORDER BY id DESC
            """
        )

        if anciennes.empty:
            st.info("Aucune demande dans l’historique.")

        else:
            st.dataframe(
                anciennes[
                    [
                        "client_nom",
                        "pays",
                        "whatsapp",
                        "service",
                        "besoin",
                        "urgence",
                        "statut",
                        "notes",
                    ]
                ],
                use_container_width=True,
                hide_index=True,
            )


# ======================================================
# PAGE PROJETS
# ======================================================

def page_projets():
    header()
    st.title("Projets")
    st.caption("Création, modification, phases, suivi, liens client et historique.")

    actifs, historique = st.tabs(["Projets actifs", "Historique"])

    # ==================================================
    # ONGLET PROJETS ACTIFS
    # ==================================================

    with actifs:
        if "show_project_form" not in st.session_state:
            st.session_state.show_project_form = False

        if st.button("➕ Ajouter un projet"):
            st.session_state.show_project_form = not st.session_state.show_project_form

        # ==================================================
        # CREATION PROJET
        # ==================================================

        if st.session_state.show_project_form:
            demandes = fetch_df(
                """
                SELECT * FROM demandes
                WHERE statut IN ('Nouvelle', 'En discussion', 'Acceptée')
                ORDER BY id DESC
                """
            )

            type_projet = st.radio(
                "Type projet",
                TYPES_PROJET,
                horizontal=True,
                key="type_projet_creation"
            )

            if type_projet == "Une phase":
                nb_phases = 1
            else:
                nb_phases = st.selectbox(
                    "Nombre de phases",
                    [2, 3, 4, 5, 6, 7, 8, 9, 10],
                    index=1,
                    key="nb_phases_select"
                )

            with st.form("create_project", clear_on_submit=False):
                demande_id = None

                if not demandes.empty:
                    demande_id = st.selectbox(
                        "Associer à une demande",
                        [None] + demandes["id"].tolist(),
                        format_func=lambda x:
                            "Aucune"
                            if x is None
                            else f"{demandes[demandes['id']==x].iloc[0]['client_nom']} — {demandes[demandes['id']==x].iloc[0]['service']}"
                    )

                col1, col2 = st.columns(2)

                with col1:
                    client_nom = st.text_input("Client *")
                    contact = st.text_input("Contact WhatsApp")

                with col2:
                    deadline = st.date_input(
                        "Deadline client",
                        value=date.today() + timedelta(days=7)
                    )
                    priorite = st.selectbox("Priorité", PRIORITES, index=2)
                    montant_total = st.number_input(
                        "Montant total",
                        min_value=0.0,
                        step=5000.0
                    )

                description = st.text_area("Demande / description")

                st.subheader("Phases du projet")

                phases_input = []

                for i in range(int(nb_phases)):
                    c1, c2 = st.columns(2)

                    with c1:
                        nom_phase = st.text_input(
                            f"Nom phase {i+1}",
                            value=f"Phase {i+1}",
                            key=f"phase_nom_create_{int(nb_phases)}_{i}"
                        )

                    with c2:
                        duree_heures = st.number_input(
                            f"Durée phase {i+1} (heures)",
                            min_value=1,
                            value=1,
                            step=1,
                            key=f"phase_duree_create_{int(nb_phases)}_{i}"
                        )

                    phases_input.append(
                        (
                            i + 1,
                            nom_phase,
                            int(duree_heures) * 60
                        )
                    )

                notes = st.text_area("Notes projet")
                submitted = st.form_submit_button("Créer le projet")

            if submitted:
                if not client_nom.strip():
                    st.error("Le nom du client est obligatoire.")
                    return

                execute_query(
                    """
                    INSERT INTO projets (
                        demande_id, client_nom, contact, description,
                        type_projet, deadline, statut, priorite,
                        montant_total, montant_paye, montant_restant, notes,
                        token_client
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    [
                        demande_id,
                        client_nom.strip(),
                        contact.strip(),
                        description.strip(),
                        type_projet,
                        deadline.isoformat(),
                        "En cours",
                        priorite,
                        float(montant_total),
                        0,
                        float(montant_total),
                        notes.strip(),
                        generer_token_client()
                    ]
                )

                projet_id = int(
                    fetch_df("SELECT MAX(id) AS id FROM projets").iloc[0]["id"]
                )

                for ordre, nom_phase, duree_minutes in phases_input:
                    statut_phase = "Active" if ordre == 1 else "En attente"

                    execute_query(
                        """
                        INSERT INTO phases (
                            projet_id, ordre, nom_phase, duree_estimee,
                            duree_restante, statut, notes
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        [
                            projet_id,
                            int(ordre),
                            nom_phase.strip(),
                            int(duree_minutes),
                            int(duree_minutes),
                            statut_phase,
                            ""
                        ]
                    )

                creer_paiements_projet(projet_id)

                if demande_id:
                    execute_query(
                        "UPDATE demandes SET statut='Acceptée' WHERE id=?",
                        [int(demande_id)]
                    )

                generer_planning()

                st.session_state.show_project_form = False
                st.success("Projet créé.")
                st.rerun()

        # ==================================================
        # TABLE PROJETS ACTIFS
        # ==================================================

        projets = fetch_df(
            """
            SELECT * FROM projets
            WHERE statut='En cours'
            ORDER BY deadline ASC
            """
        )

        if projets.empty:
            st.info("Aucun projet actif.")

        else:
            st.dataframe(
                projets[
                    [
                        "id",
                        "client_nom",
                        "description",
                        "type_projet",
                        "deadline",
                        "priorite",
                        "montant_total",
                        "montant_paye",
                        "montant_restant"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

            # ==================================================
            # LIEN PORTAIL CLIENT
            # ==================================================

            st.divider()
            st.subheader("Lien portail client sécurisé")

            selected_link = st.selectbox(
                "Projet pour lien client",
                projets["id"].tolist(),
                format_func=lambda x:
                    f"{projets[projets['id']==x].iloc[0]['client_nom']} — {projets[projets['id']==x].iloc[0]['description']}"
            )

            projet_link = projets[projets["id"] == selected_link].iloc[0]

            if not projet_link.get("token_client", ""):
                nouveau_token = generer_token_client()

                execute_query(
                    """
                    UPDATE projets
                    SET token_client=?
                    WHERE id=?
                    """,
                    [
                        nouveau_token,
                        int(selected_link)
                    ]
                )

                st.rerun()

            lien_client = f"http://localhost:8501/?client={projet_link['token_client']}"

            st.text_input(
                "Lien sécurisé client",
                value=lien_client
            )

            st.code(lien_client)

            st.caption("Copie ce lien et envoie-le au client. Il ne contient plus l’ID du projet.")

            # ==================================================
            # MODIFIER PROJET
            # ==================================================

            st.divider()
            st.subheader("Modifier un projet")

            selected = st.selectbox(
                "Projet à modifier",
                projets["id"].tolist(),
                format_func=lambda x:
                    f"{projets[projets['id']==x].iloc[0]['client_nom']} — deadline {projets[projets['id']==x].iloc[0]['deadline']}"
            )

            projet = fetch_df(
                "SELECT * FROM projets WHERE id=?",
                [int(selected)]
            ).iloc[0]

            phases = fetch_df(
                """
                SELECT * FROM phases
                WHERE projet_id=?
                ORDER BY ordre ASC
                """,
                [int(selected)]
            )

            with st.form("edit_project"):
                col1, col2 = st.columns(2)

                with col1:
                    edit_client = st.text_input(
                        "Client",
                        value=projet["client_nom"]
                    )

                    edit_contact = st.text_input(
                        "Contact WhatsApp",
                        value=projet["contact"] or ""
                    )

                    edit_description = st.text_area(
                        "Description",
                        value=projet["description"] or ""
                    )

                with col2:
                    edit_deadline = st.date_input(
                        "Nouvelle deadline",
                        value=date.fromisoformat(projet["deadline"])
                    )

                    edit_priorite = st.selectbox(
                        "Priorité",
                        PRIORITES,
                        index=PRIORITES.index(projet["priorite"])
                        if projet["priorite"] in PRIORITES
                        else 1
                    )

                    edit_statut = st.selectbox(
                        "Statut",
                        STATUTS_PROJET,
                        index=STATUTS_PROJET.index(projet["statut"])
                        if projet["statut"] in STATUTS_PROJET
                        else 0
                    )

                    edit_montant = st.number_input(
                        "Montant total",
                        min_value=0.0,
                        value=float(projet["montant_total"] or 0),
                        step=5000.0
                    )

                st.subheader("Modifier les phases")

                phases_modifiees = []

                for _, ph in phases.iterrows():
                    st.markdown(f"**Phase {int(ph['ordre'])}**")

                    c1, c2, c3 = st.columns(3)

                    with c1:
                        nom_phase = st.text_input(
                            "Nom",
                            value=ph["nom_phase"],
                            key=f"edit_phase_nom_{int(ph['id'])}"
                        )

                    with c2:
                        duree_heures = st.number_input(
                            "Durée restante en heures",
                            min_value=0,
                            value=max(
                                0,
                                int(
                                    (
                                        ph["duree_restante"]
                                        or ph["duree_estimee"]
                                        or 60
                                    ) / 60
                                )
                            ),
                            step=1,
                            key=f"edit_phase_duree_{int(ph['id'])}"
                        )

                    with c3:
                        statut_phase = st.selectbox(
                            "Statut",
                            STATUTS_PHASE,
                            index=STATUTS_PHASE.index(ph["statut"])
                            if ph["statut"] in STATUTS_PHASE
                            else 0,
                            key=f"edit_phase_statut_{int(ph['id'])}"
                        )

                    phases_modifiees.append(
                        {
                            "id": int(ph["id"]),
                            "nom_phase": nom_phase,
                            "duree_restante": int(duree_heures) * 60,
                            "statut": statut_phase
                        }
                    )

                submitted_edit = st.form_submit_button("💾 Enregistrer les modifications")

            if submitted_edit:
                execute_query(
                    """
                    UPDATE projets
                    SET client_nom=?, contact=?, description=?, deadline=?,
                        priorite=?, statut=?, montant_total=?
                    WHERE id=?
                    """,
                    [
                        edit_client.strip(),
                        edit_contact.strip(),
                        edit_description.strip(),
                        edit_deadline.isoformat(),
                        edit_priorite,
                        edit_statut,
                        float(edit_montant),
                        int(selected)
                    ]
                )

                for ph in phases_modifiees:
                    execute_query(
                        """
                        UPDATE phases
                        SET nom_phase=?, duree_restante=?, statut=?
                        WHERE id=?
                        """,
                        [
                            ph["nom_phase"].strip(),
                            int(ph["duree_restante"]),
                            ph["statut"],
                            int(ph["id"])
                        ]
                    )

                    supprimer_planning_source("Phase", int(ph["id"]))

                recalculer_paiement_projet(int(selected))
                generer_planning()

                st.success("Projet modifié et planning recalculé.")
                st.rerun()

            # ==================================================
            # ACTIONS RAPIDES
            # ==================================================

            st.divider()
            st.subheader("Actions rapides")

            c1, c2 = st.columns(2)

            if c1.button("⏸️ Suspendre ce projet"):
                execute_query(
                    """
                    UPDATE projets
                    SET statut='Suspendu'
                    WHERE id=?
                    """,
                    [int(selected)]
                )

                for _, ph in phases.iterrows():
                    supprimer_planning_source("Phase", int(ph["id"]))

                st.success("Projet suspendu.")
                st.rerun()

            if c2.button("🏁 Terminer ce projet"):
                execute_query(
                    """
                    UPDATE projets
                    SET statut='Terminé'
                    WHERE id=?
                    """,
                    [int(selected)]
                )

                for _, ph in phases.iterrows():
                    supprimer_planning_source("Phase", int(ph["id"]))

                generer_planning()

                st.success("Projet terminé.")
                st.rerun()

    # ==================================================
    # ONGLET HISTORIQUE
    # ==================================================

    with historique:
        projets_hist = fetch_df(
            """
            SELECT * FROM projets
            WHERE statut IN ('Suspendu', 'Terminé')
            ORDER BY id DESC
            """
        )

        if projets_hist.empty:
            st.info("Aucun projet dans l’historique.")

        else:
            st.dataframe(
                projets_hist[
                    [
                        "id",
                        "client_nom",
                        "description",
                        "type_projet",
                        "deadline",
                        "statut",
                        "priorite",
                        "montant_total",
                        "montant_paye",
                        "montant_restant"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

            st.divider()
            st.subheader("Réactiver un projet suspendu")

            suspendus = projets_hist[projets_hist["statut"] == "Suspendu"]

            if suspendus.empty:
                st.info("Aucun projet suspendu à réactiver.")

            else:
                selected_hist = st.selectbox(
                    "Projet suspendu",
                    suspendus["id"].tolist(),
                    format_func=lambda x:
                        f"{suspendus[suspendus['id']==x].iloc[0]['client_nom']} — {suspendus[suspendus['id']==x].iloc[0]['description']}"
                )

                if st.button("🔄 Réactiver ce projet"):
                    execute_query(
                        """
                        UPDATE projets
                        SET statut='En cours'
                        WHERE id=?
                        """,
                        [int(selected_hist)]
                    )

                    phases_reactivation = fetch_df(
                        """
                        SELECT * FROM phases
                        WHERE projet_id=?
                        ORDER BY ordre ASC
                        """,
                        [int(selected_hist)]
                    )

                    if not phases_reactivation.empty:
                        active_exist = phases_reactivation[
                            phases_reactivation["statut"] == "Active"
                        ]

                        if active_exist.empty:
                            first_phase = phases_reactivation.iloc[0]

                            execute_query(
                                """
                                UPDATE phases
                                SET statut='Active'
                                WHERE id=?
                                """,
                                [int(first_phase["id"])]
                            )

                    generer_planning()

                    st.success("Projet réactivé et planning recalculé.")
                    st.rerun()
# ======================================================
# PAGE PAIEMENTS
# ======================================================

def page_paiements():
    header()
    st.title("Paiements")
    st.caption("Suivi financier des projets actifs ou suspendus uniquement.")

    projets = fetch_df(
        """
        SELECT *
        FROM projets
        WHERE statut!='Terminé'
        ORDER BY statut ASC, deadline ASC
        """
    )

    if projets.empty:
        st.info("Aucun projet actif ou suspendu à suivre côté paiement.")
        return

    for _, projet in projets.iterrows():
        recalculer_paiement_projet(int(projet["id"]))

    projets = fetch_df(
        """
        SELECT *
        FROM projets
        WHERE statut!='Terminé'
        ORDER BY statut ASC, deadline ASC
        """
    )

    lignes = []

    for _, projet in projets.iterrows():
        paiements = fetch_df(
            """
            SELECT *
            FROM paiements
            WHERE projet_id=?
            ORDER BY date_paiement DESC, id DESC
            """,
            [int(projet["id"])],
        )

        date_dernier_paiement = ""

        if not paiements.empty:
            paiements_dates = paiements[paiements["date_paiement"].notna()]
            if not paiements_dates.empty:
                date_dernier_paiement = paiements_dates.iloc[0]["date_paiement"]

        montant_total = float(projet["montant_total"] or 0)
        montant_paye = float(projet["montant_paye"] or 0)
        montant_restant = max(0, montant_total - montant_paye)

        if montant_restant <= 0:
            statut_paiement = "Payé"
        elif montant_paye > 0:
            statut_paiement = "Partiel"
        else:
            statut_paiement = "Non payé"

        if projet["type_projet"] == "Une phase":
            date_attendue = "Avant exécution"
        else:
            date_attendue = "Fin du projet"

        lignes.append(
            {
                "ID Projet": int(projet["id"]),
                "Client": projet["client_nom"],
                "Projet": projet["description"],
                "Type projet": projet["type_projet"],
                "Statut projet": projet["statut"],
                "Deadline": projet["deadline"],
                "Montant total": montant_total,
                "Montant payé": montant_paye,
                "Reste à payer": montant_restant,
                "Statut paiement": statut_paiement,
                "Dernier paiement": date_dernier_paiement,
                "Paiement attendu": date_attendue,
            }
        )

    suivi = pd.DataFrame(lignes)

    total_attendu = suivi["Montant total"].sum()
    total_paye = suivi["Montant payé"].sum()
    total_restant = suivi["Reste à payer"].sum()

    c1, c2, c3 = st.columns(3)
    c1.metric("Total attendu", format_money(total_attendu))
    c2.metric("Total payé", format_money(total_paye))
    c3.metric("Reste à encaisser", format_money(total_restant))

    st.divider()
    st.subheader("Suivi des paiements par projet")

    affichage = suivi.copy()
    affichage["Montant total"] = affichage["Montant total"].apply(format_money)
    affichage["Montant payé"] = affichage["Montant payé"].apply(format_money)
    affichage["Reste à payer"] = affichage["Reste à payer"].apply(format_money)

    st.dataframe(
        affichage,
        use_container_width=True,
        hide_index=True,
    )

    st.divider()
    st.subheader("Enregistrer un paiement")

    projets_a_payer = suivi[suivi["Reste à payer"] > 0]

    if projets_a_payer.empty:
        st.success("Tous les projets actifs/suspendus sont payés.")
        return

    selected = st.selectbox(
        "Projet",
        projets_a_payer["ID Projet"].tolist(),
        format_func=lambda x: (
            f"{projets_a_payer[projets_a_payer['ID Projet'] == x].iloc[0]['Client']} — "
            f"reste {format_money(projets_a_payer[projets_a_payer['ID Projet'] == x].iloc[0]['Reste à payer'])}"
        ),
    )

    projet = projets_a_payer[projets_a_payer["ID Projet"] == selected].iloc[0]

    with st.form("add_payment_project"):
        montant = st.number_input(
            "Montant reçu",
            min_value=0.0,
            max_value=float(projet["Reste à payer"]),
            value=float(projet["Reste à payer"]),
            step=5000.0,
        )

        note = st.text_input("Note")
        submitted = st.form_submit_button("Valider paiement")

    if submitted:
        if montant <= 0:
            st.error("Le montant doit être supérieur à 0.")
            return

        execute_query(
            """
            INSERT INTO paiements (
                projet_id, type_paiement, montant_attendu,
                montant_paye, statut, date_paiement, note
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            [
                int(selected),
                "Versement",
                float(montant),
                float(montant),
                "Payé",
                date.today().isoformat(),
                note.strip(),
            ],
        )

        recalculer_paiement_projet(int(selected))
        generer_planning()

        st.success("Paiement enregistré.")
        st.rerun()


def page_dashboard():
    header()
    st.title("Dashboard exécutif")
    st.caption("Vue globale : demandes, projets, planning, paiements et alertes.")

    generer_planning()

    demandes_nouvelles = fetch_df(
        "SELECT * FROM demandes WHERE statut='Nouvelle'"
    )

    projets_actifs = fetch_df(
        "SELECT * FROM projets WHERE statut='En cours'"
    )

    projets_suspendus = fetch_df(
        "SELECT * FROM projets WHERE statut='Suspendu'"
    )

    projets_termines = fetch_df(
        "SELECT * FROM projets WHERE statut='Terminé'"
    )

    projets_all = fetch_df("SELECT * FROM projets")

    planning_semaine = fetch_df(
        """
        SELECT * FROM planning
        WHERE date_tache BETWEEN ? AND ?
        AND statut!='Terminé'
        """,
        [
            debut_semaine().isoformat(),
            (debut_semaine() + timedelta(days=6)).isoformat()
        ],
    )

    if projets_all.empty:
        total_ca = 0
        total_paye = 0
        total_restant = 0
    else:
        total_ca = projets_all["montant_total"].fillna(0).sum()
        total_paye = projets_all["montant_paye"].fillna(0).sum()
        total_restant = projets_all["montant_restant"].fillna(0).sum()

    st.subheader("Vue financière")

    c1, c2, c3 = st.columns(3)
    c1.metric("Chiffre d’affaires signé", format_money(total_ca))
    c2.metric("Montant encaissé", format_money(total_paye))
    c3.metric("Reste à encaisser", format_money(total_restant))

    st.divider()

    st.subheader("Activité commerciale")

    c4, c5, c6, c7 = st.columns(4)
    c4.metric("Demandes nouvelles", len(demandes_nouvelles))
    c5.metric("Projets actifs", len(projets_actifs))
    c6.metric("Projets suspendus", len(projets_suspendus))
    c7.metric("Projets terminés", len(projets_termines))

    st.divider()

    st.subheader("Charge opérationnelle")

    charge = len(planning_semaine)
    capacite = sum(len(heures_disponibles(debut_semaine() + timedelta(days=i))) for i in range(7))
    taux_charge = round((charge / capacite) * 100, 1) if capacite else 0

    c8, c9, c10 = st.columns(3)
    c8.metric("Tâches cette semaine", charge)
    c9.metric("Capacité semaine", f"{capacite} h")
    c10.metric("Taux de charge", f"{taux_charge} %")

    if taux_charge >= 90:
        st.markdown(
            """
            <div class="alert-red">
            🚨 Charge critique cette semaine. Évite d’ajouter de nouveaux engagements sans décaler une deadline ou chercher une assistance.
            </div>
            """,
            unsafe_allow_html=True,
        )
    elif taux_charge >= 70:
        st.markdown(
            """
            <div class="alert-orange">
            ⚠️ Charge élevée cette semaine. Prudence avant d’accepter un nouveau projet urgent.
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="alert-green">
            ✅ Charge maîtrisée cette semaine.
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.divider()

    st.subheader("Alertes intelligentes")

    alertes = analyser_surcharge()

    if not alertes:
        st.success("Aucune alerte critique détectée.")
    else:
        for alerte in alertes:
            classe = "alert-red" if alerte["niveau"] == "critique" else "alert-orange"
            st.markdown(
                f"""
                <div class="{classe}">
                {alerte['projet']} — {alerte['message']}<br>
                Recommandation : {alerte['recommandation']}
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.divider()

    st.subheader("Projets urgents")

    urgents = fetch_df(
        """
        SELECT client_nom, description, deadline, priorite, montant_restant
        FROM projets
        WHERE statut='En cours'
        ORDER BY deadline ASC
        LIMIT 5
        """
    )

    if urgents.empty:
        st.info("Aucun projet actif.")
    else:
        urgents["montant_restant"] = urgents["montant_restant"].apply(format_money)
        st.dataframe(urgents, use_container_width=True, hide_index=True)


def page_portail_client(token_client):
    inject_css(public=True)

    projet = fetch_df(
        """
        SELECT * FROM projets
        WHERE token_client=?
        """,
        [str(token_client)],
    )

    if projet.empty:
        st.error("Lien client invalide ou projet introuvable.")
        return

    projet = projet.iloc[0]
    projet_id = int(projet["id"])

    recalculer_paiement_projet(projet_id)

    projet = fetch_df(
        """
        SELECT * FROM projets
        WHERE id=?
        """,
        [projet_id],
    ).iloc[0]

    phases = fetch_df(
        """
        SELECT * FROM phases
        WHERE projet_id=?
        ORDER BY ordre ASC
        """,
        [projet_id],
    )

    st.markdown(
        """
        <div class="hero">
            <h1>Espace client STIN CONSULT</h1>
            <p>Suivi simplifié de votre projet</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Avancement du projet")

    deadline = date.fromisoformat(projet["deadline"])
    aujourd_hui = date.today()

    total_phases = len(phases)

    if total_phases > 0:
        phases_terminees = len(
            phases[phases["statut"].isin(["Terminée", "Validée"])]
        )
        progression = phases_terminees / total_phases
    else:
        phases_terminees = 0
        progression = 0

    st.progress(progression)
    st.caption(f"{phases_terminees}/{total_phases} jalon(s) terminé(s)")

    if aujourd_hui > deadline and projet["statut"] != "Terminé":
        st.markdown(
            '<div class="alert-red">⚠️ Le projet présente un risque de retard.</div>',
            unsafe_allow_html=True,
        )
    elif (deadline - aujourd_hui).days <= 2 and projet["statut"] != "Terminé":
        st.markdown(
            '<div class="alert-orange">⚠️ Le projet approche de sa date prévue de livraison.</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="alert-green">✅ Le projet est en cours de traitement.</div>',
            unsafe_allow_html=True,
        )

    st.divider()
    st.subheader("Jalons du projet")

    if phases.empty:
        st.info("Aucun jalon disponible pour le moment.")
    else:
        cols = st.columns(total_phases)

        for index, (_, phase) in enumerate(phases.iterrows()):
            statut = phase["statut"]

            if statut in ["Terminée", "Validée"]:
                couleur = "#16a34a"
                texte = "Terminé"
            elif statut == "Active":
                couleur = "#2563eb"
                texte = "En cours"
            else:
                couleur = "#d1d5db"
                texte = "À venir"

            with cols[index]:
                html_jalon = f"""
                <div style="
                    background:{couleur};
                    color:white;
                    padding:22px;
                    border-radius:18px;
                    text-align:center;
                    font-weight:800;
                    min-height:120px;
                    display:flex;
                    flex-direction:column;
                    justify-content:center;
                    align-items:center;
                    gap:10px;
                ">
                    <div style="font-size:22px; font-weight:900;">
                        Jalon {int(phase['ordre'])}
                    </div>
                    <div style="font-size:15px; font-weight:700;">
                        {phase['nom_phase']}
                    </div>
                    <div style="font-size:13px; font-weight:600; opacity:0.95;">
                        {texte}
                    </div>
                </div>
                """

                st.markdown(html_jalon, unsafe_allow_html=True)

    st.divider()
    st.subheader("Situation financière")

    montant_total = float(projet["montant_total"] or 0)
    montant_paye = float(projet["montant_paye"] or 0)
    montant_restant = float(projet["montant_restant"] or 0)

    c1, c2, c3 = st.columns(3)
    c1.metric("Montant total", format_money(montant_total))
    c2.metric("Déjà payé", format_money(montant_paye))
    c3.metric("Reste à payer", format_money(montant_restant))

    if montant_restant <= 0:
        st.markdown(
            '<div class="alert-green">✅ Paiement complet enregistré.</div>',
            unsafe_allow_html=True,
        )
    elif montant_paye > 0:
        st.markdown(
            '<div class="alert-orange">Paiement partiel enregistré. Un solde reste à régler.</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="alert-blue">Aucun paiement enregistré pour le moment.</div>',
            unsafe_allow_html=True,
        )

    st.divider()

    st.markdown(
        """
        <div class="alert-blue">
        Pour toute question, veuillez contacter STIN CONSULT directement par WhatsApp.
        </div>
        """,
        unsafe_allow_html=True,
    )

# ======================================================
# ROUTER ADMIN
# ======================================================

def admin_app():
    inject_css(public=False)

    st.sidebar.markdown("# STIN")
    st.sidebar.caption("Operating System")
    st.sidebar.markdown("### Menu")

    pages = {
    "Dashboard": page_dashboard,
    "Aujourd’hui": page_aujourdhui,
    "Semaine": page_semaine,
    "Demandes": page_demandes,
    "Projets": page_projets,
    "Paiements": page_paiements,
}

    choice = st.sidebar.radio(
        "Menu principal",
        list(pages.keys()),
        label_visibility="collapsed",
    )

    pages[choice]()


# ======================================================
# MAIN
# ======================================================

def main():
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon="📊",
        layout="wide",
    )

    init_db()

    public_mode = st.query_params.get("public", "0") == "1"
    admin_mode = st.query_params.get("admin", "0") == "1"
    client_id = st.query_params.get("client", "")

    # =========================================
    # MODE PORTAIL CLIENT
    # =========================================
    if client_id:
        page_portail_client(client_id)
        return

    # =========================================
    # MODE ADMIN SÉCURISÉ
    # =========================================
    if admin_mode:
        if check_admin_access():
            admin_app()
        return

    # =========================================
    # MODE FORMULAIRE PUBLIC PAR DÉFAUT
    # =========================================
    page_formulaire_public()
    return


if __name__ == "__main__":
    main()