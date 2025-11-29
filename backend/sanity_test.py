import requests
import json
from datetime import datetime

BASE = "http://127.0.0.1:5000/api"

def print_section(title):
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


print_section("1) Criando Tutor")

resp = requests.post(f"{BASE}/tutores", json={
    "nome": "Maria Silva",
    "telefone": "11999999999",
    "cpf": "123.456.789-00",
    "email": "maria@example.com",
    "cep": "12345-678",
    "endereco": "Rua A",
    "numero": "123",
    "cidade": "São Paulo",
    "estado": "SP"
})
print(resp.status_code, resp.text)
tutor = resp.json()
tutor_id = tutor["id"]


print_section("2) Criando Pet")

resp = requests.post(f"{BASE}/pets", json={
    "nome": "Rex",
    "especie": "cachorro",
    "raca": "SRD",
    "sexo": "M",
    "data_nascimento": "2018-05-10",
    "peso": 12.5,
    "cor": "Caramelo",
    "tutor_id": tutor_id
})
print(resp.status_code, resp.text)
pet = resp.json()
pet_id = pet["id"]


print_section("3) Criando Veterinário")

resp = requests.post(f"{BASE}/veterinarios", json={
    "nome": "Dr João",
    "crmv": "CRMV1234",
    "telefone": "1188888888"
})
print(resp.status_code, resp.text)
vet = resp.json()
vet_id = vet["id"]


print_section("4) Criando Consulta")

agora = datetime.now().isoformat()

resp = requests.post(f"{BASE}/consultas", json={
    "pet_id": pet_id,
    "veterinario_id": vet_id,
    "data_hora": agora,
    "motivo": "Consulta de rotina"
})
print(resp.status_code, resp.text)
consulta = resp.json()
consulta_id = consulta["id"]

print_section("5) Criando Produto (Vacina)")

resp = requests.post(f"{BASE}/produtos-servicos", json={
    "tipo": "vacina",
    "nome": "V10",
    "descricao": "Vacina polivalente",
    "valor": 120.00,
    "estoque": 30
})
print(resp.status_code, resp.text)
produto = resp.json()
produto_id = produto["id"]


print_section("6) Registrando Vacina")

resp = requests.post(f"{BASE}/vacinas", json={
    "pet_id": pet_id,
    "produto_id": produto_id,
    "veterinario_id": vet_id,
    "data_aplicacao": "2025-01-20",
    "lote": "L12345",
    "proxima_dose": "2025-02-20",
    "observacoes": "Animal reagiu bem"
})
print(resp.status_code, resp.text)
vacina = resp.json()
vacina_id = vacina["id"]


print_section("7) Criando Exame")

resp = requests.post(f"{BASE}/exames", json={
    "pet_id": pet_id,
    "produto_id": produto_id,
    "data_solicitacao": "2025-01-21",
    "resultado": "Aguardando",
    "observacoes": "Exame de sangue"
})
print(resp.status_code, resp.text)

print_section("8) Checando Dados Iniciais")

resp = requests.get(f"{BASE}/dados-iniciais")
print(resp.status_code)
print(json.dumps(resp.json(), indent=4, ensure_ascii=False))

print("\n\nTESTE DE SANIDADE FINALIZADO COM SUCESSO!")
