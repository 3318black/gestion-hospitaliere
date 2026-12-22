from flask import Blueprint, flash, redirect, render_template, url_for

from database import db
from forms import ConsultationForm
from models import Consultation

consultations_bp = Blueprint('consultations', __name__, url_prefix='/consultations')


@consultations_bp.route('/')
def index():
    consultations = Consultation.query.order_by(Consultation.date_consultation.desc()).all()
    return render_template('consultations/index.html', consultations=consultations)


@consultations_bp.route('/ajouter', methods=['GET', 'POST'])
@consultations_bp.route('/modifier/<int:id>', methods=['GET', 'POST'])
def form(id=None):
    consultation = db.get_or_404(Consultation, id) if id else None
    form = ConsultationForm(obj=consultation)
    if form.validate_on_submit():
        if consultation is None:
            consultation = Consultation()
            db.session.add(consultation)
        form.populate_obj(consultation)
        db.session.commit()
        flash('Consultation enregistrée avec succès.', 'success')
        return redirect(url_for('consultations.index'))
    title = 'Modifier la consultation' if consultation else 'Nouvelle consultation'
    return render_template('consultations/form.html', form=form, title=title)


@consultations_bp.route('/supprimer/<int:id>', methods=['POST'])
def supprimer(id):
    consultation = db.get_or_404(Consultation, id)
    if consultation.prescriptions:
        flash('Cette consultation a des prescriptions : supprimez-les d\'abord.', 'warning')
        return redirect(url_for('consultations.index'))
    db.session.delete(consultation)
    db.session.commit()
    flash('Consultation supprimée.', 'info')
    return redirect(url_for('consultations.index'))
