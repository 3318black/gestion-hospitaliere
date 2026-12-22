"""Formulaires des modules services, chambres, médicaments, admissions,
consultations et prescriptions.

Chaque champ porte exactement le nom de la colonne du modèle : les contrôleurs
enregistrent avec ``form.populate_obj``, qui copie champ par champ, et un champ
au nom différent n'atteindrait jamais la base. Les formulaires des patients et
des médecins sont définis dans leurs contrôleurs respectifs.
"""

from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DateField,
    DateTimeLocalField,
    IntegerField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, InputRequired, Length, NumberRange, Optional, ValidationError

from models import Chambre, Consultation, Medecin, Medicament, Patient, Service


def optional_id(value):
    """Convertit la valeur d'une liste déroulante facultative en identifiant ou None."""
    if value in (None, "", "None"):
        return None
    return int(value)


NO_CHOICE = (None, "—")


def patient_choices():
    return [(p.id, f"{p.nom} {p.prenom}") for p in Patient.query.order_by(Patient.nom, Patient.prenom)]


def medecin_choices():
    return [(m.id, f"Dr {m.nom} {m.prenom}") for m in Medecin.query.order_by(Medecin.nom, Medecin.prenom)]


def service_choices():
    return [(s.id, s.nom) for s in Service.query.order_by(Service.nom)]


def chambre_choices():
    return [(c.id, f"Chambre {c.numero}") for c in Chambre.query.order_by(Chambre.numero)]


def consultation_choices():
    return [
        (c.id, f"#{c.id} · {c.date_consultation:%d/%m/%Y} · {c.patient.nom} {c.patient.prenom}")
        for c in Consultation.query.order_by(Consultation.date_consultation.desc())
    ]


def medicament_choices():
    return [(m.id, m.nom) for m in Medicament.query.order_by(Medicament.nom)]


class ServiceForm(FlaskForm):
    nom = StringField("Nom du service", validators=[DataRequired(), Length(max=100)])
    description = TextAreaField("Description", validators=[Optional()])
    submit = SubmitField("Enregistrer")


class ChambreForm(FlaskForm):
    numero = StringField("Numéro de chambre", validators=[DataRequired(), Length(max=20)])
    type = StringField("Type de chambre", validators=[Optional(), Length(max=50)])
    occupee = BooleanField("Occupée")
    service_id = SelectField("Service", coerce=optional_id)
    submit = SubmitField("Enregistrer")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.service_id.choices = [NO_CHOICE, *service_choices()]


class MedicamentForm(FlaskForm):
    nom = StringField("Nom", validators=[DataRequired(), Length(max=100)])
    description = TextAreaField("Description", validators=[Optional()])
    # InputRequired et non DataRequired : un stock de 0 est une valeur légitime.
    stock = IntegerField("Stock", default=0, validators=[InputRequired(), NumberRange(min=0)])
    submit = SubmitField("Enregistrer")


class AdmissionForm(FlaskForm):
    patient_id = SelectField("Patient", coerce=int, validators=[DataRequired()])
    chambre_id = SelectField("Chambre", coerce=optional_id)
    date_admission = DateField("Date d'admission", validators=[DataRequired()])
    date_sortie = DateField("Date de sortie", validators=[Optional()])
    raison = TextAreaField("Motif d'admission", validators=[Optional()])
    submit = SubmitField("Enregistrer")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient_id.choices = patient_choices()
        self.chambre_id.choices = [NO_CHOICE, *chambre_choices()]

    def validate_date_sortie(self, field):
        if field.data and self.date_admission.data and field.data < self.date_admission.data:
            raise ValidationError("La date de sortie précède la date d'admission.")


class ConsultationForm(FlaskForm):
    patient_id = SelectField("Patient", coerce=int, validators=[DataRequired()])
    medecin_id = SelectField("Médecin", coerce=optional_id)
    date_consultation = DateTimeLocalField(
        "Date et heure", format="%Y-%m-%dT%H:%M", validators=[DataRequired()]
    )
    notes = TextAreaField("Notes", validators=[Optional()])
    submit = SubmitField("Enregistrer")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient_id.choices = patient_choices()
        self.medecin_id.choices = [NO_CHOICE, *medecin_choices()]


class PrescriptionForm(FlaskForm):
    """Une prescription et une ligne de médicament.

    Le modèle autorise plusieurs médicaments par prescription (table
    Prescription_Medicaments) ; le formulaire en gère un, ce qui couvre le cas
    courant sans JavaScript. Les lignes supplémentaires créées par ailleurs
    sont conservées et affichées.
    """

    consultation_id = SelectField("Consultation", coerce=int, validators=[DataRequired()])
    date_prescription = DateField("Date de prescription", validators=[DataRequired()])
    instructions = TextAreaField("Instructions", validators=[Optional()])
    medicament_id = SelectField("Médicament", coerce=optional_id)
    quantite = IntegerField("Quantité", validators=[Optional(), NumberRange(min=1)])
    submit = SubmitField("Enregistrer")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.consultation_id.choices = consultation_choices()
        self.medicament_id.choices = [NO_CHOICE, *medicament_choices()]

    def validate_quantite(self, field):
        if self.medicament_id.data and not field.data:
            raise ValidationError("Indiquez la quantité du médicament prescrit.")
