from flask import Blueprint, flash, redirect, render_template, request, url_for

from database import db
from forms import PrescriptionForm
from models import Prescription, PrescriptionMedicament

prescriptions_bp = Blueprint('prescriptions', __name__, url_prefix='/prescriptions')


def _first_line(prescription):
    """Ligne de médicament éditée par le formulaire : la première, dans un ordre stable."""
    if prescription is None or prescription.id is None:
        return None
    return (
        PrescriptionMedicament.query.filter_by(prescription_id=prescription.id)
        .order_by(PrescriptionMedicament.medicament_id)
        .first()
    )


@prescriptions_bp.route('/')
def index():
    prescriptions = Prescription.query.order_by(Prescription.date_prescription.desc()).all()
    return render_template('prescriptions/index.html', prescriptions=prescriptions)


@prescriptions_bp.route('/ajouter', methods=['GET', 'POST'])
@prescriptions_bp.route('/modifier/<int:id>', methods=['GET', 'POST'])
def form(id=None):
    prescription = db.get_or_404(Prescription, id) if id else None
    form = PrescriptionForm(obj=prescription)
    if request.method == 'GET':
        line = _first_line(prescription)
        if line:
            form.medicament_id.data = line.medicament_id
            form.quantite.data = line.quantite

    if form.validate_on_submit():
        if prescription is None:
            prescription = Prescription()
            db.session.add(prescription)
        # Affectation explicite plutôt que populate_obj : medicament_id et
        # quantite appartiennent à la table de liaison, pas à la prescription.
        prescription.consultation_id = form.consultation_id.data
        prescription.date_prescription = form.date_prescription.data
        prescription.instructions = form.instructions.data
        db.session.flush()  # attribue un identifiant à une nouvelle prescription

        medicament_id, quantite = form.medicament_id.data, form.quantite.data
        line = _first_line(prescription)
        if line is not None and line.medicament_id != medicament_id:
            db.session.delete(line)
            line = None
        if medicament_id:
            line = line or PrescriptionMedicament.query.filter_by(
                prescription_id=prescription.id, medicament_id=medicament_id
            ).first()
            if line is None:
                db.session.add(PrescriptionMedicament(
                    prescription_id=prescription.id, medicament_id=medicament_id, quantite=quantite
                ))
            else:
                line.quantite = quantite

        db.session.commit()
        flash('Prescription enregistrée avec succès.', 'success')
        return redirect(url_for('prescriptions.index'))

    title = 'Modifier la prescription' if prescription else 'Nouvelle prescription'
    return render_template('prescriptions/form.html', form=form, title=title)


@prescriptions_bp.route('/supprimer/<int:id>', methods=['POST'])
def supprimer(id):
    prescription = db.get_or_404(Prescription, id)
    # Aucune cascade n'est déclarée sur la table de liaison : ses lignes partent d'abord.
    PrescriptionMedicament.query.filter_by(prescription_id=prescription.id).delete()
    db.session.delete(prescription)
    db.session.commit()
    flash('Prescription supprimée.', 'info')
    return redirect(url_for('prescriptions.index'))
