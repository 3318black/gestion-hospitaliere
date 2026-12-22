from flask import Blueprint, flash, redirect, render_template, url_for

from database import db
from forms import MedicamentForm
from models import Medicament

medicaments_bp = Blueprint('medicaments', __name__, url_prefix='/medicaments')


@medicaments_bp.route('/')
def index():
    medicaments = Medicament.query.order_by(Medicament.nom).all()
    return render_template('medicaments/index.html', medicaments=medicaments)


@medicaments_bp.route('/ajouter', methods=['GET', 'POST'])
@medicaments_bp.route('/modifier/<int:id>', methods=['GET', 'POST'])
def form(id=None):
    medicament = db.get_or_404(Medicament, id) if id else None
    form = MedicamentForm(obj=medicament)
    if form.validate_on_submit():
        if medicament is None:
            medicament = Medicament()
            db.session.add(medicament)
        form.populate_obj(medicament)
        db.session.commit()
        flash('Médicament enregistré avec succès.', 'success')
        return redirect(url_for('medicaments.index'))
    title = 'Modifier le médicament' if medicament else 'Ajouter un médicament'
    return render_template('medicaments/form.html', form=form, title=title)


@medicaments_bp.route('/supprimer/<int:id>', methods=['POST'])
def supprimer(id):
    medicament = db.get_or_404(Medicament, id)
    if medicament.prescriptions:
        flash('Ce médicament figure sur des prescriptions : il ne peut pas être supprimé.', 'warning')
        return redirect(url_for('medicaments.index'))
    db.session.delete(medicament)
    db.session.commit()
    flash('Médicament supprimé.', 'info')
    return redirect(url_for('medicaments.index'))
