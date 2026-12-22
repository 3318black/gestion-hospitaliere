from datetime import datetime, timezone

# Une seule instance partagée : une instance locale ici n'était jamais
# enregistrée auprès de l'application, et chaque requête levait une RuntimeError.
from database import db

class Service(db.Model):
    __tablename__ = 'Services'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    
    # Relations avec jointure explicite (résout le problème principal)
    medecins = db.relationship(
        'Medecin',
        back_populates='service',
        primaryjoin='Service.id == Medecin.service_id'
    )
    
    chambres = db.relationship(
        'Chambre',
        back_populates='service',
        primaryjoin='Service.id == Chambre.service_id'
    )


class Medecin(db.Model):
    __tablename__ = 'Medecins'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(50), nullable=False)
    prenom = db.Column(db.String(50), nullable=False)
    specialite = db.Column(db.String(100))
    
    service_id = db.Column(db.Integer, db.ForeignKey('Services.id'), nullable=True)
    
    service = db.relationship(
        'Service',
        back_populates='medecins',
        primaryjoin='Medecin.service_id == Service.id'
    )
    
    # Relation ajoutée (décommentée) pour résoudre l'erreur SQLAlchemy
    consultations = db.relationship('Consultation', back_populates='medecin')


class Chambre(db.Model):
    __tablename__ = 'Chambres'
    
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(20), nullable=False, unique=True)
    type = db.Column(db.String(50))
    occupee = db.Column(db.Boolean, default=False)
    
    service_id = db.Column(db.Integer, db.ForeignKey('Services.id'), nullable=True)
    
    service = db.relationship(
        'Service',
        back_populates='chambres',
        primaryjoin='Chambre.service_id == Service.id'
    )
    
    admissions = db.relationship('Admission', back_populates='chambre')


class Patient(db.Model):
    __tablename__ = 'Patients'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(50), nullable=False)
    prenom = db.Column(db.String(50), nullable=False)
    date_naissance = db.Column(db.Date)
    adresse = db.Column(db.Text)
    telephone = db.Column(db.String(20))
    
    admissions = db.relationship('Admission', back_populates='patient')
    consultations = db.relationship('Consultation', back_populates='patient')


class Admission(db.Model):
    __tablename__ = 'Admissions'  # Correction : ajouté les underscores manquants
    
    id = db.Column(db.Integer, primary_key=True)
    date_admission = db.Column(db.Date, nullable=False)
    date_sortie = db.Column(db.Date)
    raison = db.Column(db.Text)
    
    patient_id = db.Column(db.Integer, db.ForeignKey('Patients.id'), nullable=False)
    chambre_id = db.Column(db.Integer, db.ForeignKey('Chambres.id'), nullable=True)
    
    patient = db.relationship('Patient', back_populates='admissions')
    chambre = db.relationship('Chambre', back_populates='admissions')


class Consultation(db.Model):
    __tablename__ = 'Consultations'
    
    id = db.Column(db.Integer, primary_key=True)
    date_consultation = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    notes = db.Column(db.Text)
    
    medecin_id = db.Column(db.Integer, db.ForeignKey('Medecins.id'), nullable=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('Patients.id'), nullable=False)
    
    medecin = db.relationship('Medecin', back_populates='consultations')
    patient = db.relationship('Patient', back_populates='consultations')
    
    prescriptions = db.relationship('Prescription', back_populates='consultation')


class Prescription(db.Model):
    __tablename__ = 'Prescriptions'
    
    id = db.Column(db.Integer, primary_key=True)
    date_prescription = db.Column(db.Date, nullable=False, default=lambda: datetime.now(timezone.utc).date())
    instructions = db.Column(db.Text)
    
    consultation_id = db.Column(db.Integer, db.ForeignKey('Consultations.id'), nullable=False)
    consultation = db.relationship('Consultation', back_populates='prescriptions')
    
    medicaments = db.relationship('PrescriptionMedicament', back_populates='prescription')


class Medicament(db.Model):
    __tablename__ = 'Medicaments'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    stock = db.Column(db.Integer, default=0)
    
    prescriptions = db.relationship('PrescriptionMedicament', back_populates='medicament')


class PrescriptionMedicament(db.Model):
    __tablename__ = 'Prescription_Medicaments'
    
    prescription_id = db.Column(db.Integer, db.ForeignKey('Prescriptions.id'), primary_key=True)
    medicament_id = db.Column(db.Integer, db.ForeignKey('Medicaments.id'), primary_key=True)
    quantite = db.Column(db.Integer, nullable=False)
    
    prescription = db.relationship('Prescription', back_populates='medicaments')
    medicament = db.relationship('Medicament', back_populates='prescriptions')