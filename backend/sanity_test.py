import requests
import sys

URL_API = 'http://127.0.0.1:5000/api'


def falhar(msg):
    print('FALHA:', msg)
    sys.exit(1)


# 1. Obter dados iniciais
r = requests.get(f'{URL_API}/dados-iniciais')
if r.status_code != 200:
    falhar('GET dados-iniciais status ' + str(r.status_code))
print('OK: GET dados-iniciais')


# 2. Criar tutor
r = requests.post(f'{URL_API}/tutores',
                  json={'nome': 'Teste', 'telefone': '1234'})
if r.status_code != 201:
    falhar('POST tutor failed ' + str(r.status_code) + ' ' + r.text)
tutor = r.json()
print('OK: POST tutor', tutor)


# 3. Criar pet (precisa de tutor_id)
tid = tutor['id']
r = requests.post(f'{URL_API}/pets', json={
    'nome': 'Bidu',
    'especie': 'cão',
    'raca': 'SRD',
    'tutor_id': tid
})
if r.status_code != 201:
    falhar('POST pet failed ' + str(r.status_code) + ' ' + r.text)
pet = r.json()
print('OK: POST pet', pet)


# 4. Criar consulta
r = requests.post(f'{URL_API}/consultas', json={
    'data_hora': '2025-10-30T10:00:00',
    'veterinario': 'Dr Teste',
    'pet_id': pet['id']
})
if r.status_code != 201:
    falhar('POST consulta failed ' + str(r.status_code) + ' ' + r.text)
consulta = r.json()
print('OK: POST consulta', consulta)


# 5. Atualizar tutor
r = requests.put(f'{URL_API}/tutores/{tid}', json={'nome': 'Teste2'})
if r.status_code != 200:
    falhar('PUT tutor failed ' + str(r.status_code) + ' ' + r.text)
print('OK: PUT tutor', r.json())


# 6. Excluir consulta
cid = consulta['id']
r = requests.delete(f'{URL_API}/consultas/{cid}')
if r.status_code != 200:
    falhar('DELETE consulta failed ' + str(r.status_code) + ' ' + r.text)
print('OK: DELETE consulta')


# 7. Excluir pet
pid = pet['id']
r = requests.delete(f'{URL_API}/pets/{pid}')
if r.status_code != 200:
    falhar('DELETE pet failed ' + str(r.status_code) + ' ' + r.text)
print('OK: DELETE pet')


# 8. Excluir tutor
r = requests.delete(f'{URL_API}/tutores/{tid}')
if r.status_code != 200:
    falhar('DELETE tutor failed ' + str(r.status_code) + ' ' + r.text)
print('OK: DELETE tutor')

print('\nAll sanity tests passed')
