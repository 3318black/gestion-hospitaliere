from flask import Flask, render_template
from database import db  # Assurez-vous que database.py définit db = SQLAlchemy()
from models import Service, Medecin, Patient, Chambre, Admission, Consultation, Medicament, Prescription, PrescriptionMedicament  # Ajouté PrescriptionMedicament pour être complet
from sqlalchemy import func

from config import Config

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

# create_all ne crée que les tables absentes et ne modifie jamais une table
# existante : sans risque sur une base SQL Server déjà peuplée, indispensable
# sur une base neuve, qui sinon n'a aucune table.
with app.app_context():
    db.create_all()

# Importer et enregistrer les blueprints
from controllers.services_controller import services_bp
from controllers.medecins_controller import medecins_bp
from controllers.patients_controller import patients_bp
from controllers.chambres_controller import chambres_bp
from controllers.admissions_controller import admissions_bp
from controllers.consultations_controller import consultations_bp
from controllers.medicaments_controller import medicaments_bp
from controllers.prescriptions_controller import prescriptions_bp
from controllers.reports_controller import reports_bp

app.register_blueprint(services_bp)
app.register_blueprint(medecins_bp)
app.register_blueprint(patients_bp)
app.register_blueprint(chambres_bp)
app.register_blueprint(admissions_bp)
app.register_blueprint(consultations_bp)
app.register_blueprint(medicaments_bp)
app.register_blueprint(prescriptions_bp)
app.register_blueprint(reports_bp)

# Route principale - Dashboard
@app.route('/')
def index():
    try:
        # Statistiques générales
        stats = {
            'total_patients': Patient.query.count(),
            'total_medecins': Medecin.query.count(),
            'total_admissions': Admission.query.filter(Admission.date_sortie.is_(None)).count(),
            'total_services': Service.query.count()
        }
        
        # Consultations récentes (5 dernières)
        recent_consultations = Consultation.query.order_by(Consultation.date_consultation.desc()).limit(5).all()
        
        # Statistiques des chambres par service
        chambres_stats = []
        services = Service.query.all()
        
        for service in services:
            chambres = Chambre.query.filter_by(service_id=service.id).all()
            total = len(chambres)
            
            # Compter les chambres occupées
            chambres_occupees_ids = [adm.chambre_id for adm in Admission.query.filter(Admission.date_sortie.is_(None)).all()]
            occupees = sum(1 for c in chambres if c.id in chambres_occupees_ids)
            disponibles = total - occupees
            
            chambres_stats.append({
                'service': service.nom,
                'total': total,
                'occupees': occupees,
                'disponibles': disponibles
            })
        
        return render_template('index.html', 
                             stats=stats, 
                             recent_consultations=recent_consultations,
                             chambres_stats=chambres_stats)
    except Exception as e:
        # Gestion d'erreur basique pour déboguer
        return f"Erreur dans le dashboard : {str(e)}", 500


if __name__ == '__main__':
    app.run(debug=True)