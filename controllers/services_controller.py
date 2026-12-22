from flask import Blueprint, flash, redirect, render_template, url_for

from database import db
from forms import ServiceForm
from models import Service

services_bp = Blueprint('services', __name__, url_prefix='/services')


@services_bp.route('/')
def index():
    services = Service.query.order_by(Service.nom).all()
    return render_template('services/index.html', services=services)


@services_bp.route('/ajouter', methods=['GET', 'POST'])
@services_bp.route('/modifier/<int:id>', methods=['GET', 'POST'])
def form(id=None):
    service = db.get_or_404(Service, id) if id else None
    form = ServiceForm(obj=service)
    if form.validate_on_submit():
        if service is None:
            service = Service()
            db.session.add(service)
        form.populate_obj(service)
        db.session.commit()
        flash('Service enregistré avec succès.', 'success')
        return redirect(url_for('services.index'))
    title = 'Modifier le service' if service else 'Ajouter un service'
    return render_template('services/form.html', form=form, title=title)


@services_bp.route('/supprimer/<int:id>', methods=['POST'])
def supprimer(id):
    service = db.get_or_404(Service, id)
    # Supprimer un service rattaché laisserait des médecins et des chambres
    # pointer vers un identifiant disparu.
    if service.medecins or service.chambres:
        flash('Ce service a encore des médecins ou des chambres : réaffectez-les avant de le supprimer.', 'warning')
        return redirect(url_for('services.index'))
    db.session.delete(service)
    db.session.commit()
    flash('Service supprimé.', 'info')
    return redirect(url_for('services.index'))
