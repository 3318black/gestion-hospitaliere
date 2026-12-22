from flask import Blueprint, flash, redirect, render_template, url_for

from database import db
from forms import AdmissionForm
from models import Admission

admissions_bp = Blueprint('admissions', __name__, url_prefix='/admissions')


@admissions_bp.route('/')
def index():
    admissions = Admission.query.order_by(Admission.date_admission.desc()).all()
    return render_template('admissions/index.html', admissions=admissions)


@admissions_bp.route('/ajouter', methods=['GET', 'POST'])
@admissions_bp.route('/modifier/<int:id>', methods=['GET', 'POST'])
def form(id=None):
    admission = db.get_or_404(Admission, id) if id else None
    form = AdmissionForm(obj=admission)
    if form.validate_on_submit():
        if admission is None:
            admission = Admission()
            db.session.add(admission)
        form.populate_obj(admission)
        db.session.commit()
        flash('Admission enregistrée avec succès.', 'success')
        return redirect(url_for('admissions.index'))
    title = "Modifier l'admission" if admission else 'Nouvelle admission'
    return render_template('admissions/form.html', form=form, title=title)


@admissions_bp.route('/supprimer/<int:id>', methods=['POST'])
def supprimer(id):
    admission = db.get_or_404(Admission, id)
    db.session.delete(admission)
    db.session.commit()
    flash('Admission supprimée.', 'info')
    return redirect(url_for('admissions.index'))
