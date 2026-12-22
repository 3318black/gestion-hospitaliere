from flask import Blueprint, flash, redirect, render_template, url_for

from database import db
from forms import ChambreForm
from models import Chambre

chambres_bp = Blueprint('chambres', __name__, url_prefix='/chambres')


@chambres_bp.route('/')
def index():
    chambres = Chambre.query.order_by(Chambre.numero).all()
    return render_template('chambres/index.html', chambres=chambres)


@chambres_bp.route('/ajouter', methods=['GET', 'POST'])
@chambres_bp.route('/modifier/<int:id>', methods=['GET', 'POST'])
def form(id=None):
    chambre = db.get_or_404(Chambre, id) if id else None
    form = ChambreForm(obj=chambre)
    if form.validate_on_submit():
        doublons = Chambre.query.filter(Chambre.numero == form.numero.data)
        if chambre is not None:
            # Jamais « id != NULL » : en SQL cette comparaison n'est jamais vraie.
            doublons = doublons.filter(Chambre.id != chambre.id)
        doublon = doublons.first()
        if doublon:
            form.numero.errors.append('Ce numéro de chambre existe déjà.')
        else:
            if chambre is None:
                chambre = Chambre()
                db.session.add(chambre)
            form.populate_obj(chambre)
            db.session.commit()
            flash('Chambre enregistrée avec succès.', 'success')
            return redirect(url_for('chambres.index'))
    title = 'Modifier la chambre' if chambre else 'Ajouter une chambre'
    return render_template('chambres/form.html', form=form, title=title)


@chambres_bp.route('/supprimer/<int:id>', methods=['POST'])
def supprimer(id):
    chambre = db.get_or_404(Chambre, id)
    if chambre.admissions:
        flash("Cette chambre figure dans des admissions : elle ne peut pas être supprimée.", 'warning')
        return redirect(url_for('chambres.index'))
    db.session.delete(chambre)
    db.session.commit()
    flash('Chambre supprimée.', 'info')
    return redirect(url_for('chambres.index'))
