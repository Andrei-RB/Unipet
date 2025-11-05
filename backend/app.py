from datetime import datetime
import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

from models import banco, Tutor, Pet, Consulta

# carregar variáveis de ambiente do arquivo backend/.env (robusto mesmo quando iniciado da raiz)
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))


app = Flask(__name__)
CORS(app)

# Configuração do banco de dados (Postgres em produção; SQLite fallback local)
db_url = os.environ.get('DATABASE_URL')

# Se a variável vier definida como uma URI SQLite relativa (ex: sqlite:///instance/clinic.db),
# converte para um caminho absoluto relativo ao diretório `backend`.
if db_url and db_url.startswith('sqlite:///'):
    rel_path = db_url[len('sqlite:///'):]
    # considera caminho absoluto se começa com / (unix) ou tem drive letter (Ex: C:)
    if not (rel_path.startswith('/') or (len(rel_path) >= 2 and rel_path[1] == ':')):
        abs_path = os.path.join(os.path.dirname(__file__), rel_path)
        db_url = 'sqlite:///' + abs_path.replace('\\', '/')

if not db_url:
    print("DATABASE_URL não encontrada, usando SQLite local.")
    db_path = os.path.join(os.path.dirname(__file__), 'instance', 'clinic.db')
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    # Normaliza barras para formar uma URI SQLite válida no Windows
    db_url = 'sqlite:///' + db_path.replace('\\', '/')
elif db_url.startswith('postgres://'):
    db_url = db_url.replace('postgres://', 'postgresql://', 1)

app.config['SQLALCHEMY_DATABASE_URI'] = db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

print(
    f"[DEBUG] SQLALCHEMY_DATABASE_URI={app.config['SQLALCHEMY_DATABASE_URI']}")

# Inicializa o DB (banco foi criado em models.py)
banco.init_app(app)


@app.route('/api/tutores', methods=['POST'])
def criar_tutor():
    data = request.get_json() or {}
    nome = data.get('nome')
    telefone = data.get('telefone')
    if not nome or not telefone:
        return jsonify({'error': 'nome e telefone são obrigatórios'}), 400
    tutor = Tutor(nome=nome, telefone=telefone)
    banco.session.add(tutor)
    banco.session.commit()
    return jsonify(tutor.to_dict()), 201


@app.route('/api/tutores', methods=['GET'])
def listar_tutores():
    tutores = Tutor.query.all()
    return jsonify([t.to_dict() for t in tutores])


@app.route('/api/tutores/<int:id>', methods=['GET'])
def obter_tutor(id):
    tutor = Tutor.query.get_or_404(id)
    return jsonify(tutor.to_dict())


@app.route('/api/tutores/<int:id>', methods=['PUT'])
def atualizar_tutor(id):
    tutor = Tutor.query.get_or_404(id)
    data = request.get_json() or {}
    tutor.nome = data.get('nome', tutor.nome)
    tutor.telefone = data.get('telefone', tutor.telefone)
    banco.session.commit()
    return jsonify(tutor.to_dict())


@app.route('/api/tutores/<int:id>', methods=['DELETE'])
def excluir_tutor(id):
    tutor = Tutor.query.get_or_404(id)
    banco.session.delete(tutor)
    banco.session.commit()
    return jsonify({'result': True})


@app.route('/api/pets', methods=['POST'])
def criar_pet():
    data = request.get_json() or {}
    nome = data.get('nome')
    especie = data.get('especie')
    raca = data.get('raca')
    tutor_id = data.get('tutor_id')
    if not nome or not especie or not tutor_id:
        return jsonify({'error': 'nome, especie e tutor_id são obrigatórios'}), 400
    # garante que o tutor existe
    tutor = Tutor.query.get(tutor_id)
    if not tutor:
        return jsonify({'error': 'tutor não encontrado'}), 404
    pet = Pet(nome=nome, especie=especie, raca=raca, tutor_id=tutor_id)
    banco.session.add(pet)
    banco.session.commit()
    return jsonify(pet.to_dict()), 201


@app.route('/api/pets', methods=['GET'])
def listar_pets():
    pets = Pet.query.all()
    return jsonify([p.to_dict() for p in pets])


@app.route('/api/pets/<int:id>', methods=['GET'])
def obter_pet(id):
    pet = Pet.query.get_or_404(id)
    return jsonify(pet.to_dict())


@app.route('/api/pets/<int:id>', methods=['PUT'])
def atualizar_pet(id):
    pet = Pet.query.get_or_404(id)
    data = request.get_json() or {}
    pet.nome = data.get('nome', pet.nome)
    pet.especie = data.get('especie', pet.especie)
    pet.raca = data.get('raca', pet.raca)
    tutor_id = data.get('tutor_id', pet.tutor_id)
    # valida tutor
    if tutor_id != pet.tutor_id:
        tutor = Tutor.query.get(tutor_id)
        if not tutor:
            return jsonify({'error': 'tutor não encontrado'}), 404
        pet.tutor_id = tutor_id
    banco.session.commit()
    return jsonify(pet.to_dict())


@app.route('/api/pets/<int:id>', methods=['DELETE'])
def excluir_pet(id):
    pet = Pet.query.get_or_404(id)
    banco.session.delete(pet)
    banco.session.commit()
    return jsonify({'result': True})


@app.route('/api/consultas', methods=['POST'])
def criar_consulta():
    data = request.get_json() or {}
    data_hora = data.get('data_hora')
    descricao = data.get('descricao')
    veterinario = data.get('veterinario')
    pet_id = data.get('pet_id')
    if not data_hora or not veterinario or not pet_id:
        return jsonify({'error': 'data_hora, veterinario e pet_id são obrigatórios'}), 400
    # parse data_hora (espera ISO format)
    try:
        dh = datetime.fromisoformat(data_hora)
    except Exception:
        return jsonify({'error': 'data_hora deve estar em ISO 8601'}), 400
    pet = Pet.query.get(pet_id)
    if not pet:
        return jsonify({'error': 'pet não encontrado'}), 404
    consulta = Consulta(data_hora=dh, descricao=descricao,
                        veterinario=veterinario, pet_id=pet_id)
    banco.session.add(consulta)
    banco.session.commit()
    return jsonify(consulta.to_dict()), 201


@app.route('/api/consultas', methods=['GET'])
def listar_consultas():
    consultas = Consulta.query.all()
    return jsonify([c.to_dict() for c in consultas])


@app.route('/api/consultas/<int:id>', methods=['DELETE'])
def excluir_consulta(id):
    consulta = Consulta.query.get_or_404(id)
    banco.session.delete(consulta)
    banco.session.commit()
    return jsonify({'result': True})


@app.route('/api/dados-iniciais', methods=['GET'])
def dados_iniciais():
    tutores = Tutor.query.all()
    pets = Pet.query.all()
    consultas = Consulta.query.all()
    return jsonify({
        'tutores': [t.to_dict() for t in tutores],
        'pets': [p.to_dict() for p in pets],
        'consultas': [c.to_dict() for c in consultas]
    })


if __name__ == '__main__':
    # cria as tabelas se necessário
    with app.app_context():
        banco.create_all()
    app.run(host='127.0.0.1', port=5000, debug=True)
