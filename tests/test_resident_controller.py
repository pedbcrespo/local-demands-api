from config.db_config import db
from model import Address, Resident, Demand
from model.enums import State 
from repository.demand_repository import DemandRepository
from repository.resident_repository import ResidentRepository

BASE_URL = "/local-demands/residents"

def test_create_resident(client, app):
    with app.app_context():
        add1 = Address(
            street="Av. Atlântica",
            district="Copacabana",
            city="Rio de Janeiro",
            state=State.RJ.code
        )
        add1.id = 1
        db.session.add_all([add1])
        db.session.commit()

    resident_request = {
            "full_name": "Fulano de Teste Testado",
            "phone": "22998765432",
            "address_id": 1,
            "password": "test-password-123"
        }
    
    response = client.post(f"{BASE_URL}/register", json=resident_request)
    assert response.status_code == 200
    assert response.json["full_name"] == "Fulano de Teste Testado"
    assert "password" not in response.json
    with app.app_context():
        stored_resident = ResidentRepository().get(1)
        assert stored_resident.password != resident_request['password']
        assert stored_resident.check_password(resident_request['password'])

def test_get_resident(client, app):
    TEST_RESIDENT_ID = 1
    with app.app_context():
        address = Address(
            street="Av. Atlântica",
            district="Copacabana",
            city="Rio de Janeiro",
            state=State.RJ.code
        )
        address.id = 1
        db.session.add_all([address])
        db.session.commit()

        resident = Resident(
            full_name="Fulano de Teste",
            phone="22999999999",
            address_id=1,
            password="fixture-password",
        )
        resident.id = TEST_RESIDENT_ID
        db.session.add_all([resident])
        db.session.commit()

        response = client.get(f"{BASE_URL}/{TEST_RESIDENT_ID}")
        assert response.status_code == 200
        assert 'id' in response.json
        assert 'password' not in response.json

def test_update_resident(client, app):
    TEST_RESIDENT_ID = 1
    with app.app_context():
        address = Address(
            street="Av. Atlântica",
            district="Copacabana",
            city="Rio de Janeiro",
            state=State.RJ.code
        )
        address.id = 1
        db.session.add_all([address])
        db.session.commit()

        resident = Resident(
            full_name="Fulano de Teste",
            phone="22999999999",
            address_id=1,
            password="fixture-password",
        )
        resident.id = TEST_RESIDENT_ID
        db.session.add_all([resident])
        db.session.commit()

    PHONE_TEST = "22997845162"

    request = {
        'full_name':"Fulano de Teste",
        'phone':PHONE_TEST,
        'address_id':1,
        'password': 'new-test-password-123'
    }

    response = client.put(f"{BASE_URL}/update/{TEST_RESIDENT_ID}", json=request)

    assert response.status_code == 200
    assert response.json.get('phone') is not None and response.json.get('phone') == PHONE_TEST
    with app.app_context():
        stored_resident = ResidentRepository().get(TEST_RESIDENT_ID)
        assert stored_resident.check_password('new-test-password-123')

def test_delete_resident(client, app):
    TEST_RESIDENT_ID = 1
    with app.app_context():
        address = Address(
            street="Av. Atlântica",
            district="Copacabana",
            city="Rio de Janeiro",
            state=State.RJ.code
        )
        address.id = 1
        db.session.add_all([address])
        db.session.commit()

        resident = Resident(
            full_name="Fulano de Teste",
            phone="22999999999",
            address_id=1,
            password="fixture-password",
        )
        resident.id = TEST_RESIDENT_ID
        db.session.add_all([resident])
        db.session.commit()

    response = client.delete(f"{BASE_URL}/delete/{TEST_RESIDENT_ID}")

    assert response.status_code == 200
    assert response.json.get('success')
        
def test_delete_resident_with_existing_demands(client, app):
    TEST_RESIDENT_ID = 1
    ADDRESS_ID = 1
    with app.app_context():
        address = Address(
            street="Av. Atlântica",
            district="Copacabana",
            city="Rio de Janeiro",
            state=State.RJ.code
        )
        address.id = 1
        db.session.add_all([address])
        db.session.commit()

        resident = Resident(
            full_name="Fulano de Teste",
            phone="22999999999",
            address_id=ADDRESS_ID,
            password="fixture-password",
        )
        resident.id = TEST_RESIDENT_ID
        db.session.add_all([resident])
        db.session.commit()

        demand = Demand(
            title="Test Demand",
            description="This is a test demand.",
            resident_id=TEST_RESIDENT_ID,
            address_id=ADDRESS_ID,
            type="EMERGENCY"
        )
        DemandRepository().create(demand)

    response = client.delete(f"{BASE_URL}/delete/{TEST_RESIDENT_ID}")

    assert response.status_code == 400
    assert not response.json.get('success')
