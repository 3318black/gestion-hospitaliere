# controllers/medecins_controller.py
from flask import Blueprint, render_template, redirect, url_for, flash
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, SubmitField
from wtforms.validators import DataRequired
from database import db
from models import Medecin, Service

medecins_bp = Blueprint('medecins', __name__, url_prefix='/medecins')

class MedecinForm(FlaskForm):
    nom = StringField('Nom', validators=[DataRequired()])
    prenom = StringField('Prénom', validators=[DataRequired()])
    specialite = StringField('Spécialité')
    service_id = SelectField('Service', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Enregistrer')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remplir la liste déroulante des services
        self.service_id.choices = [(s.id, s.nom) for s in Service.query.order_by(Service.nom).all()]

@medecins_bp.route('/')
def lista():
    medecins = Medecin.query.all()
    return render_template('medecins/lista.html', medecins=medecins)

@medecins_bp.route('/nuevo', methods=['GET', 'POST'])
def nuevo():
    form = MedecinForm()
    if form.validate_on_submit():
        medecin = Medecin(
            nom=form.nom.data,
            prenom=form.prenom.data,
            specialite=form.specialite.data,
            service_id=form.service_id.data
        )
        db.session.add(medecin)
        db.session.commit()
        flash('Médecin créé avec succès', 'success')
        return redirect(url_for('medecins.lista'))
    return render_template('medecins/nuevo.html', form=form)

@medecins_bp.route('/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):
    medecin = db.get_or_404(Medecin, id)
    form = MedecinForm(obj=medecin)
    if form.validate_on_submit():
        form.populate_obj(medecin)
        db.session.commit()
        flash('Médecin modifié', 'success')
        return redirect(url_for('medecins.lista'))
    return render_template('medecins/editar.html', form=form, medecin=medecin)

@medecins_bp.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    medecin = db.get_or_404(Medecin, id)
    if medecin.consultations:
        flash('Ce médecin a des consultations enregistrées : il ne peut pas être supprimé.', 'warning')
        return redirect(url_for('medecins.lista'))
    db.session.delete(medecin)
    db.session.commit()
    flash('Médecin supprimé', 'danger')
    return redirect(url_for('medecins.lista'))