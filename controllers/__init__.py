from flask import render_template

# === IMPORTS SÉCURISÉS : on importe seulement ce qui existe déjà à 100% ===
from .patients_controller import patients_bp
from .medecins_controller import medecins_bp

# === LES AUTRES : COMMENTÉS JUSQU'À CE QUE TU AIES CRÉÉ LES FICHIERS ===
# from .services_controller import services_bp
# from .chambres_controller import chambres_bp
# from .admissions_controller import admissions_bp
# from .consultations_controller import consultations_bp
# from .prescriptions_controller import prescriptions_bp
# from .medicaments_controller import medicaments_bp
# from .reports_controller import reports_bp


def init_routes(app):
    """
    Enregistre tous les blueprints de l'application
    et définit la route d'accueil
    """
    # On enregistre seulement ceux qui sont importés sans erreur
    app.register_blueprint(patients_bp)
    app.register_blueprint(medecins_bp)

    # Décommente les lignes ci-dessous au fur et à mesure que tu crées les controllers
    # app.register_blueprint(services_bp)
    # app.register_blueprint(chambres_bp)
    # app.register_blueprint(admissions_bp)
    # app.register_blueprint(consultations_bp)
    # app.register_blueprint(prescriptions_bp)
    # app.register_blueprint(medicaments_bp)
    # app.register_blueprint(reports_bp)

    @app.route('/')
    def index():
        return render_template('index.html')