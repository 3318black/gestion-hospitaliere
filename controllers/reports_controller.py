from flask import Blueprint, render_template
from database import db
from models import (
    Admission,
    Service,
    Prescription,
    Medecin,
    Chambre,
    Consultation,
    Patient
)
from sqlalchemy import func
from datetime import datetime

reports_bp = Blueprint('reports', __name__, url_prefix='/rapports')

# Page d'accueil des rapports avec menu
@reports_bp.route('/')
def index():
    return render_template('reports/index.html')


# Rapport 1 : Nombre d'admissions par service
@reports_bp.route('/admissions_par_service')
def admissions_par_service():
    results = (
        db.session.query(
            Service.nom.label('service'),
            func.count(Admission.id).label('nb_admissions')
        )
        .join(Chambre, Admission.chambre_id == Chambre.id)
        .join(Service, Chambre.service_id == Service.id)
        .group_by(Service.nom)
        .all()
    )
    return render_template('reports/admissions_par_service.html', results=results)


# Rapport 2 : Nombre de prescriptions par médecin
@reports_bp.route('/prescriptions_par_medecin')
def prescriptions_par_medecin():
    results = (
        db.session.query(
            Medecin.prenom,
            Medecin.nom,
            func.count(Prescription.id).label('nb_prescriptions')
        )
        .join(Consultation, Prescription.consultation_id == Consultation.id)
        .join(Medecin, Consultation.medecin_id == Medecin.id)
        .group_by(Medecin.id, Medecin.prenom, Medecin.nom)
        .order_by(Medecin.nom, Medecin.prenom)
        .all()
    )
    return render_template('reports/prescriptions_par_medecin.html', results=results)


# Rapport 3 : Occupation des chambres par service
@reports_bp.route('/occupation_chambres')
def occupation_chambres():
    # Sous-requête : chambres actuellement occupées (admission en cours sans date_sortie)
    occupied_subquery = (
        db.session.query(Admission.chambre_id)
        .filter(Admission.date_sortie.is_(None))
        .subquery()
    )

    results = (
        db.session.query(
            Service.nom.label('service'),
            func.count(Chambre.id).label('total_chambres'),
            func.count(occupied_subquery.c.chambre_id).label('chambres_occupees')
        )
        .join(Chambre, Chambre.service_id == Service.id)
        .outerjoin(occupied_subquery, occupied_subquery.c.chambre_id == Chambre.id)
        .group_by(Service.nom)
        .all()
    )
    return render_template('reports/occupation_chambres.html', results=results)