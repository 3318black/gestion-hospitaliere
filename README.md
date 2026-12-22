# Gestion hospitalière — application Flask

Application web de gestion administrative et clinique d'un établissement de santé : services, médecins, patients, chambres, admissions, consultations, médicaments et prescriptions, avec trois rapports d'activité.

## Fonctionnalités

| Module | Ce qu'il gère |
|---|---|
| Tableau de bord | patients, médecins, admissions en cours, consultations récentes, occupation des chambres par service |
| Services | services hospitaliers, avec leurs médecins et leurs chambres |
| Médecins | spécialité et service de rattachement |
| Patients | état civil et coordonnées, fiche détaillée |
| Chambres | numéro unique, type, service, état |
| Admissions | patient, chambre, dates d'entrée et de sortie, motif |
| Consultations | patient, médecin, date et heure, notes |
| Médicaments | catalogue et stock |
| Prescriptions | issues d'une consultation, avec médicament et quantité |
| Rapports | admissions par service, prescriptions par médecin, occupation des chambres |

Les règles d'intégrité sont appliquées dans l'application : une fiche encore référencée ne peut pas être supprimée (un service qui a des chambres, un patient qui a des admissions…). Les dates de sortie antérieures à l'admission et les numéros de chambre en double sont refusés.

## Stack

Python · Flask · Flask-SQLAlchemy · Flask-WTF / WTForms · Jinja2 · Bootstrap 5 · SQL Server (pyodbc) ou SQLite · pytest

## Architecture

```
app.py              point d'entrée, tableau de bord, enregistrement des blueprints
config.py           configuration lue dans l'environnement (.env)
database.py         instance SQLAlchemy unique
models.py           9 tables : services, médecins, patients, chambres, admissions,
                    consultations, prescriptions, médicaments, lignes de prescription
forms.py            formulaires WTForms, champs nommés comme les colonnes
controllers/        un blueprint par module
templates/          Jinja2 ; _macros.html factorise formulaires et listes
tests/              parcours complet sur une base SQLite en mémoire
```

## Lancer le projet

```bash
python -m venv venv
venv\Scripts\activate            # Windows
pip install -r requirements.txt
copy .env.example .env           # facultatif : sans .env, SQLite est utilisé
python app.py
```

L'application est servie sur http://127.0.0.1:5000. Les tables absentes sont créées au démarrage ; une table existante n'est jamais modifiée.

## Tests

```bash
pip install pytest
python -m pytest
```

Le parcours crée une fiche dans chaque module, vérifie que ses 30 pages répondent, puis contrôle les règles d'intégrité : quantité de médicament enregistrée, refus des dates incohérentes et des doublons, suppressions bloquées. La base de test est en mémoire : la base réelle n'est jamais touchée.

## Limites connues

- Pas d'authentification : l'application suppose un réseau interne de confiance.
- Une prescription saisie par le formulaire porte un seul médicament ; le modèle de données en accepte plusieurs.
- Les suppressions ne sont pas protégées contre la falsification de requête (CSRF).
