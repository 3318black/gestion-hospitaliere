"""Parcours complet : une fiche créée dans chaque module, puis toutes les pages.

Les tests s'enchaînent dans l'ordre du fichier et partagent la même base : un
patient doit exister avant son admission, une consultation avant sa prescription.
"""

from models import (
    Admission,
    Chambre,
    Consultation,
    Medecin,
    Medicament,
    Patient,
    Prescription,
    PrescriptionMedicament,
    Service,
)


def post(client, url, data):
    return client.post(url, data=data, follow_redirects=False)


def test_empty_pages_render(client):
    for url in ["/", "/services/", "/chambres/", "/medecins/", "/patients/", "/admissions/",
                "/consultations/", "/medicaments/", "/prescriptions/", "/rapports/"]:
        assert client.get(url).status_code == 200, url


def test_create_one_record_per_module(client, app):
    assert post(client, "/services/ajouter", {"nom": "Cardiologie", "description": "Cœur"}).status_code == 302
    with app.app_context():
        service_id = Service.query.one().id

    assert post(client, "/chambres/ajouter", {"numero": "101", "type": "Simple", "service_id": service_id}).status_code == 302
    assert post(client, "/patients/nuevo", {"nom": "Durand", "prenom": "Alice", "date_naissance": "1980-04-02"}).status_code == 302
    assert post(client, "/medecins/nuevo", {"nom": "Martin", "prenom": "Paul", "specialite": "Cardiologue", "service_id": service_id}).status_code == 302
    assert post(client, "/medicaments/ajouter", {"nom": "Aspirine", "stock": "0"}).status_code == 302

    with app.app_context():
        patient_id = Patient.query.one().id
        chambre_id = Chambre.query.one().id
        medecin_id = Medecin.query.one().id
        medicament_id = Medicament.query.one().id

    assert post(client, "/admissions/ajouter", {"patient_id": patient_id, "chambre_id": chambre_id,
                                                "date_admission": "2026-12-01", "raison": "Douleur thoracique"}).status_code == 302
    assert post(client, "/consultations/ajouter", {"patient_id": patient_id, "medecin_id": medecin_id,
                                                   "date_consultation": "2026-12-02T10:30", "notes": "ECG normal"}).status_code == 302
    with app.app_context():
        consultation_id = Consultation.query.one().id
    assert post(client, "/prescriptions/ajouter", {"consultation_id": consultation_id, "date_prescription": "2026-12-02",
                                                   "instructions": "1 comprimé le matin", "medicament_id": medicament_id,
                                                   "quantite": "30"}).status_code == 302

    with app.app_context():
        assert Medicament.query.one().stock == 0  # un stock nul est accepté, pas rejeté comme vide
        admission = Admission.query.one()
        assert admission.raison == "Douleur thoracique" and admission.chambre_id == chambre_id
        ligne = PrescriptionMedicament.query.one()
        assert (ligne.medicament_id, ligne.quantite) == (medicament_id, 30)


def test_every_page_renders_with_data(client, app):
    with app.app_context():
        ids = {
            "services": Service.query.one().id, "chambres": Chambre.query.one().id,
            "medicaments": Medicament.query.one().id, "admissions": Admission.query.one().id,
            "consultations": Consultation.query.one().id, "prescriptions": Prescription.query.one().id,
        }
        patient_id, medecin_id = Patient.query.one().id, Medecin.query.one().id

    urls = ["/", "/rapports/", "/rapports/admissions_par_service", "/rapports/prescriptions_par_medecin",
            "/rapports/occupation_chambres", f"/patients/detalle/{patient_id}", f"/patients/editar/{patient_id}",
            f"/medecins/editar/{medecin_id}", "/medecins/", "/patients/", "/medecins/nuevo", "/patients/nuevo"]
    for module, pk in ids.items():
        urls += [f"/{module}/", f"/{module}/ajouter", f"/{module}/modifier/{pk}"]
    assert len(set(urls)) == 30
    for url in urls:
        response = client.get(url)
        assert response.status_code == 200, url

    assert "Cardiologie" in client.get("/rapports/admissions_par_service").get_data(as_text=True)
    assert "Aspirine × 30" in client.get("/prescriptions/").get_data(as_text=True)


def test_edit_form_is_prefilled(client, app):
    with app.app_context():
        prescription_id = Prescription.query.one().id
    page = client.get(f"/prescriptions/modifier/{prescription_id}").get_data(as_text=True)
    assert 'value="30"' in page


def test_exit_before_admission_is_rejected(client, app):
    with app.app_context():
        patient_id = Patient.query.one().id
    response = post(client, "/admissions/ajouter", {"patient_id": patient_id, "date_admission": "2026-12-10",
                                                    "date_sortie": "2026-12-01"})
    assert response.status_code == 200
    assert "précède" in response.get_data(as_text=True)
    with app.app_context():
        assert Admission.query.count() == 1


def test_duplicate_room_number_is_rejected(client, app):
    response = post(client, "/chambres/ajouter", {"numero": "101"})
    assert response.status_code == 200
    with app.app_context():
        assert Chambre.query.count() == 1


def test_referenced_records_cannot_be_deleted(client, app):
    with app.app_context():
        service_id, patient_id = Service.query.one().id, Patient.query.one().id
        medicament_id = Medicament.query.one().id
    post(client, f"/services/supprimer/{service_id}", {})
    post(client, f"/patients/delete/{patient_id}", {})
    post(client, f"/medicaments/supprimer/{medicament_id}", {})
    with app.app_context():
        assert Service.query.count() == 1 and Patient.query.count() == 1 and Medicament.query.count() == 1


def test_changing_the_drug_replaces_the_line(client, app):
    post(client, "/medicaments/ajouter", {"nom": "Bisoprolol", "stock": "50"})
    with app.app_context():
        prescription = Prescription.query.one()
        nouveau = Medicament.query.filter_by(nom="Bisoprolol").one().id
        data = {"consultation_id": prescription.consultation_id, "date_prescription": "2026-12-02",
                "medicament_id": nouveau, "quantite": "10"}
        prescription_id = prescription.id
    assert post(client, f"/prescriptions/modifier/{prescription_id}", data).status_code == 302
    with app.app_context():
        lignes = PrescriptionMedicament.query.all()
        assert [(l.medicament_id, l.quantite) for l in lignes] == [(nouveau, 10)]


def test_deleting_a_prescription_removes_its_lines(client, app):
    with app.app_context():
        prescription_id = Prescription.query.one().id
    assert post(client, f"/prescriptions/supprimer/{prescription_id}", {}).status_code == 302
    with app.app_context():
        assert Prescription.query.count() == 0
        assert PrescriptionMedicament.query.count() == 0
