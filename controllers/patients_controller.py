# controllers/patients_controller.py
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_wtf import FlaskForm
from wtforms import StringField, DateField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Optional
from database import db
from models import Patient

patients_bp = Blueprint('patients', __name__, url_prefix='/patients')

class PatientForm(FlaskForm):
    nom = StringField('Nom', validators=[DataRequired()])
    prenom = StringField('Prénom', validators=[DataRequired()])
    date_naissance = DateField('Date de naissance', format='%Y-%m-%d', validators=[Optional()])
    adresse = TextAreaField('Adresse')
    telephone = StringField('Téléphone')
    submit = SubmitField('Enregistrer')

@patients_bp.route('/')
def lista():
    patients = Patient.query.all()
    return render_template('patients/lista.html', patients=patients)

@patients_bp.route('/nuevo', methods=['GET', 'POST'])
def nuevo():
    form = PatientForm()
    if form.validate_on_submit():
        patient = Patient(
            nom=form.nom.data,
            prenom=form.prenom.data,
            date_naissance=form.date_naissance.data,
            adresse=form.adresse.data,
            telephone=form.telephone.data
        )
        db.session.add(patient)
        db.session.commit()
        flash('Patient créé avec succès', 'success')
        return redirect(url_for('patients.lista'))
    return render_template('patients/nuevo.html', form=form)

@patients_bp.route('/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):
    patient = db.get_or_404(Patient, id)
    form = PatientForm(obj=patient)
    if form.validate_on_submit():
        form.populate_obj(patient)
        db.session.commit()
        flash('Patient modifié avec succès', 'success')
        return redirect(url_for('patients.lista'))
    return render_template('patients/editar.html', form=form, patient=patient)

@patients_bp.route('/detalle/<int:id>')
def detalle(id):
    patient = db.get_or_404(Patient, id)
    return render_template('patients/detalle.html', patient=patient)

@patients_bp.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    patient = db.get_or_404(Patient, id)
    # Sans ce garde-fou, les admissions et consultations du patient restaient en
    # base sans patient, et leurs listes affichaient des lignes vides.
    if patient.admissions or patient.consultations:
        flash('Ce patient a des admissions ou des consultations : il ne peut pas être supprimé.', 'warning')
        return redirect(url_for('patients.lista'))
    db.session.delete(patient)
    db.session.commit()
    flash('Patient supprimé', 'danger')
    return redirect(url_for('patients.lista'))