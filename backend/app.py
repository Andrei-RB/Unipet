from datetime import datetime
import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

from models import (
    banco,
    Tutor,
    Veterinario,
    Pet,
    Consulta,
    Prontuario,
    ProdutoServico,
    Vacina,
    Exame,
)

# Carrega .env (se existir)
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

app = Flask(__name__)
CORS(app)

# Configuração do DB (Postgres/SQLite fallback)
db_url = os.environ.get('DATABASE_URL')

# Ajuste para sqlite relativo -> caminho absoluto
if db_url and db_url.startswith('sqlite:///'):
    rel_path = db_url[len('sqlite:///'):]
    if not (rel_path.startswith('/') or (len(rel_path) >= 2 and rel_path[1] == ':')):
        abs_path = os.path.join(os.path.dirname(__file__), rel_path)
        db_url = 'sqlite:///' + abs_path.replace('\\', '/')

if not db_url:
    print("DATABASE_URL não encontrada, usando SQLite local.")
    db_path = os.path.join(os.path.dirname(__file__), 'instance', 'clinic.db')
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    db_url = 'sqlite:///' + db_path.replace('\\', '/')
elif db_url.startswith('postgres://'):
    db_url = db_url.replace('postgres://', 'postgresql://', 1)

app.config['SQLALCHEMY_DATABASE_URI'] = db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

print(f"[DEBUG] SQLALCHEMY_DATABASE_URI={app.config['SQLALCHEMY_DATABASE_URI']}")

banco.init_app(app)


def parse_iso_datetime(value: str):
    if not value:
        return None
    try:
        # aceita strings ISO e também sem timezone
        return datetime.fromisoformat(value)
    except Exception:
        return None


def parse_iso_date(value: str):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value).date()
    except Exception:
        return None


def get_or_create_veterinario_by_name(nome: str):
    """Procura veterinário por nome; se não existir, cria um veterinário mínimo."""
    if not nome:
        return None
    vet = Veterinario.query.filter(Veterinario.nome == nome).first()
    if vet:
        return vet
    crmv = f"AUTO-{int(datetime.utcnow().timestamp())}"
    vet = Veterinario(nome=nome, crmv=crmv, telefone='0000')
    banco.session.add(vet)
    banco.session.commit()
    return vet


@app.route('/api/tutores', methods=['POST'])
def criar_tutor():
    data = request.get_json() or {}
    nome = data.get('nome')
    telefone = data.get('telefone')
    if not nome or not telefone:
        return jsonify({'error': 'nome e telefone são obrigatórios'}), 400
    tutor = Tutor(
        nome=nome,
        cpf=data.get('cpf'),
        telefone=telefone,
        email=data.get('email'),
        cep=data.get('cep'),
        endereco=data.get('endereco'),
        numero=data.get('numero'),
        complemento=data.get('complemento'),
        bairro=data.get('bairro'),
        cidade=data.get('cidade'),
        estado=data.get('estado'),
    )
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
    for field in ['nome', 'cpf', 'telefone', 'email', 'cep', 'endereco', 'numero', 'complemento', 'bairro', 'cidade', 'estado', 'ativo']:
        if field in data:
            setattr(tutor, field, data.get(field))
    banco.session.commit()
    return jsonify(tutor.to_dict())


@app.route('/api/tutores/<int:id>', methods=['DELETE'])
def excluir_tutor(id):
    tutor = Tutor.query.get_or_404(id)
    banco.session.delete(tutor)
    banco.session.commit()
    return jsonify({'result': True})


@app.route('/api/veterinarios', methods=['POST'])
def criar_veterinario():
    data = request.get_json() or {}
    nome = data.get('nome')
    crmv = data.get('crmv')
    telefone = data.get('telefone')
    if not nome or not crmv or not telefone:
        return jsonify({'error': 'nome, crmv e telefone são obrigatórios'}), 400
    vet = Veterinario(
        nome=nome,
        crmv=crmv,
        cpf=data.get('cpf'),
        telefone=telefone,
        email=data.get('email'),
        especialidade=data.get('especialidade')
    )
    banco.session.add(vet)
    banco.session.commit()
    return jsonify(vet.to_dict()), 201


@app.route('/api/veterinarios', methods=['GET'])
def listar_veterinarios():
    vets = Veterinario.query.all()
    return jsonify([v.to_dict() for v in vets])


@app.route('/api/veterinarios/<int:id>', methods=['GET'])
def obter_veterinario(id):
    vet = Veterinario.query.get_or_404(id)
    return jsonify(vet.to_dict())


@app.route('/api/veterinarios/<int:id>', methods=['PUT'])
def atualizar_veterinario(id):
    vet = Veterinario.query.get_or_404(id)
    data = request.get_json() or {}
    for field in ['nome', 'crmv', 'cpf', 'telefone', 'email', 'especialidade', 'ativo']:
        if field in data:
            setattr(vet, field, data.get(field))
    banco.session.commit()
    return jsonify(vet.to_dict())


@app.route('/api/veterinarios/<int:id>', methods=['DELETE'])
def excluir_veterinario(id):
    vet = Veterinario.query.get_or_404(id)
    banco.session.delete(vet)
    banco.session.commit()
    return jsonify({'result': True})


@app.route('/api/animais', methods=['POST'])
def criar_pet():
    data = request.get_json() or {}
    nome = data.get('nome')
    especie = data.get('especie')
    tutor_id = data.get('tutor_id')
    if not nome or not especie or not tutor_id:
        return jsonify({'error': 'nome, especie e tutor_id são obrigatórios'}), 400
    tutor = Tutor.query.get(tutor_id)
    if not tutor:
        return jsonify({'error': 'tutor não encontrado'}), 404
    pet = Pet(
        nome=nome,
        especie=especie,
        raca=data.get('raca'),
        sexo=data.get('sexo'),
        data_nascimento=parse_iso_date(data.get('data_nascimento')) if data.get('data_nascimento') else None,
        peso=data.get('peso'),
        cor=data.get('cor'),
        observacoes=data.get('observacoes'),
        tutor_id=tutor_id
    )
    banco.session.add(pet)
    banco.session.commit()
    return jsonify(pet.to_dict()), 201


# compatibilidade com rota antiga /api/pets (POST)
@app.route('/api/pets', methods=['POST'])
def criar_pet_compat():
    return criar_pet()


@app.route('/api/animais', methods=['GET'])
def listar_animais():
    pets = Pet.query.all()
    return jsonify([a.to_dict() for a in pets])


# compat GET /api/pets
@app.route('/api/pets', methods=['GET'])
def listar_pets_compat():
    return listar_animais()


@app.route('/api/animais/<int:id>', methods=['GET'])
def obter_pet(id):
    a = Pet.query.get_or_404(id)
    return jsonify(a.to_dict())


# compat GET /api/pets/<id>
@app.route('/api/pets/<int:id>', methods=['GET'])
def obter_pet_compat(id):
    return obter_pet(id)


@app.route('/api/animais/<int:id>', methods=['PUT'])
def atualizar_pet(id):
    pet = Pet.query.get_or_404(id)
    data = request.get_json() or {}
    for field in ['nome', 'especie', 'raca', 'sexo', 'data_nascimento', 'peso', 'cor', 'observacoes', 'ativo']:
        if field in data:
            if field == 'data_nascimento':
                pet.data_nascimento = parse_iso_date(data.get('data_nascimento'))
            else:
                setattr(pet, field, data.get(field))
    if 'tutor_id' in data and data.get('tutor_id') != pet.tutor_id:
        tutor = Tutor.query.get(data.get('tutor_id'))
        if not tutor:
            return jsonify({'error': 'novo tutor não encontrado'}), 404
        pet.tutor_id = data.get('tutor_id')
    banco.session.commit()
    return jsonify(pet.to_dict())


# compat PUT /api/pets/<id>
@app.route('/api/pets/<int:id>', methods=['PUT'])
def atualizar_pet_compat(id):
    return atualizar_pet(id)


@app.route('/api/animais/<int:id>', methods=['DELETE'])
def excluir_pet(id):
    pet = Pet.query.get_or_404(id)
    banco.session.delete(pet)
    banco.session.commit()
    return jsonify({'result': True})


# compat DELETE /api/pets/<id>
@app.route('/api/pets/<int:id>', methods=['DELETE'])
def excluir_pet_compat(id):
    return excluir_pet(id)


@app.route('/api/consultas', methods=['POST'])
def criar_consulta():
    data = request.get_json() or {}

    pet_id = data.get('pet_id') or data.get('animal_id') or data.get('pet_id')
    if not pet_id:
        return jsonify({'error': 'pet_id (ou animal_id) é obrigatório'}), 400
    pet = Pet.query.get(pet_id)
    if not pet:
        return jsonify({'error': 'pet não encontrado'}), 404

    # aceita veterinario_id ou veterinario (nome)
    veterinario_id = data.get('veterinario_id')
    if not veterinario_id and 'veterinario' in data:
        vet = get_or_create_veterinario_by_name(data.get('veterinario'))
        veterinario_id = vet.id if vet else None

    if not veterinario_id:
        return jsonify({'error': 'veterinario_id (ou veterinario nome) é obrigatório'}), 400
    vet = Veterinario.query.get(veterinario_id)
    if not vet:
        return jsonify({'error': 'veterinario não encontrado'}), 404

    data_hora = parse_iso_datetime(data.get('data_hora'))
    if not data_hora:
        return jsonify({'error': 'data_hora é obrigatória e deve ser ISO 8601'}), 400

    consulta = Consulta(
        pet_id=pet.id,
        veterinario_id=vet.id,
        data_hora=data_hora,
        motivo=data.get('motivo'),
        status=data.get('status', 'agendado')
    )
    banco.session.add(consulta)
    banco.session.commit()
    result = consulta.to_dict()
    result['veterinario'] = result.get('veterinario_nome')
    result['pet_id'] = result.get('pet_id')
    return jsonify(result), 201


@app.route('/api/consultas', methods=['GET'])
def listar_consultas():
    consultas = Consulta.query.all()
    # normalizar saída para front: include veterinario (nome) and pet_id
    out = []
    for c in consultas:
        d = c.to_dict()
        d['veterinario'] = d.get('veterinario_nome')
        d['pet_id'] = d.get('pet_id')
        out.append(d)
    return jsonify(out)


@app.route('/api/consultas/<int:id>', methods=['GET'])
def obter_consulta(id):
    c = Consulta.query.get_or_404(id)
    d = c.to_dict()
    d['veterinario'] = d.get('veterinario_nome')
    d['pet_id'] = d.get('pet_id')
    return jsonify(d)


@app.route('/api/consultas/<int:id>', methods=['PUT'])
def atualizar_consulta(id):
    consulta = Consulta.query.get_or_404(id)
    data = request.get_json() or {}

    if 'data_hora' in data:
        dh = parse_iso_datetime(data.get('data_hora'))
        if not dh:
            return jsonify({'error': 'data_hora deve ser ISO 8601 válida'}), 400
        consulta.data_hora = dh

    if 'motivo' in data:
        consulta.motivo = data.get('motivo')
    if 'status' in data:
        consulta.status = data.get('status')

    # trocar pet se solicitado (aceita pet_id ou animal_id)
    if 'pet_id' in data or 'animal_id' in data:
        new_pid = data.get('pet_id') or data.get('animal_id')
        if new_pid and new_pid != consulta.pet_id:
            a = Pet.query.get(new_pid)
            if not a:
                return jsonify({'error': 'novo pet não encontrado'}), 404
            consulta.pet_id = new_pid

    # trocar veterinario
    if 'veterinario_id' in data:
        v = Veterinario.query.get(data.get('veterinario_id'))
        if not v:
            return jsonify({'error': 'veterinario não encontrado'}), 404
        consulta.veterinario_id = v.id
    elif 'veterinario' in data:
        v = get_or_create_veterinario_by_name(data.get('veterinario'))
        consulta.veterinario_id = v.id

    banco.session.commit()
    d = consulta.to_dict()
    d['veterinario'] = d.get('veterinario_nome')
    d['pet_id'] = d.get('pet_id')
    return jsonify(d)


@app.route('/api/consultas/<int:id>', methods=['DELETE'])
def excluir_consulta(id):
    consulta = Consulta.query.get_or_404(id)
    banco.session.delete(consulta)
    banco.session.commit()
    return jsonify({'result': True})


@app.route('/api/prontuarios', methods=['POST'])
def criar_prontuario():
    data = request.get_json() or {}
    consulta_id = data.get('consulta_id')
    pet_id = data.get('pet_id')
    veterinario_id = data.get('veterinario_id')

    if not consulta_id or not pet_id or not veterinario_id:
        return jsonify({'error': 'consulta_id, pet_id e veterinario_id são obrigatórios'}), 400

    pront = Prontuario(
        consulta_id=consulta_id,
        pet_id=pet_id,
        veterinario_id=veterinario_id,
        anamnese=data.get('anamnese'),
        exame_fisico=data.get('exame_fisico'),
        diagnostico=data.get('diagnostico'),
        tratamento=data.get('tratamento'),
        prescricao=data.get('prescricao'),
        observacoes=data.get('observacoes')
    )
    banco.session.add(pront)
    banco.session.commit()
    return jsonify(pront.to_dict()), 201


@app.route('/api/prontuarios', methods=['GET'])
def listar_prontuarios():
    ps = Prontuario.query.all()
    return jsonify([p.to_dict() for p in ps])


@app.route('/api/prontuarios/<int:id>', methods=['GET'])
def obter_prontuario(id):
    p = Prontuario.query.get_or_404(id)
    return jsonify(p.to_dict())


@app.route('/api/produtos-servicos', methods=['POST'])
def criar_produto_servico():
    data = request.get_json() or {}
    tipo = data.get('tipo')
    nome = data.get('nome')
    if not tipo or not nome:
        return jsonify({'error': 'tipo e nome são obrigatórios'}), 400
    ps = ProdutoServico(
        tipo=tipo,
        nome=nome,
        descricao=data.get('descricao'),
        valor=data.get('valor'),
        estoque=data.get('estoque', 0)
    )
    banco.session.add(ps)
    banco.session.commit()
    return jsonify(ps.to_dict()), 201


@app.route('/api/produtos-servicos', methods=['GET'])
def listar_produtos_servicos():
    items = ProdutoServico.query.all()
    return jsonify([i.to_dict() for i in items])


@app.route('/api/vacinas', methods=['POST'])
def criar_vacina():
    data = request.get_json() or {}
    pet_id = data.get('pet_id')
    produto_id = data.get('produto_id')
    veterinario_id = data.get('veterinario_id')
    data_aplicacao = data.get('data_aplicacao')

    if not pet_id or not produto_id or not veterinario_id or not data_aplicacao:
        return jsonify({'error': 'pet_id, produto_id, veterinario_id e data_aplicacao são obrigatórios'}), 400

    dia = parse_iso_date(data_aplicacao)
    if not dia:
        return jsonify({'error': 'data_aplicacao deve ser formato ISO (YYYY-MM-DD)'}), 400

    v = Vacina(
        pet_id=pet_id,
        produto_id=produto_id,
        veterinario_id=veterinario_id,
        data_aplicacao=dia,
        lote=data.get('lote'),
        proxima_dose=parse_iso_date(data.get('proxima_dose')) if data.get('proxima_dose') else None,
        observacoes=data.get('observacoes')
    )
    banco.session.add(v)
    banco.session.commit()
    return jsonify(v.to_dict()), 201


@app.route('/api/vacinas', methods=['GET'])
def listar_vacinas():
    items = Vacina.query.all()
    return jsonify([i.to_dict() for i in items])


@app.route('/api/exames', methods=['POST'])
def criar_exame():
    data = request.get_json() or {}
    prontuario_id = data.get('prontuario_id')
    produto_id = data.get('produto_id')
    data_solicitacao = data.get('data_solicitacao')

    if not prontuario_id or not produto_id or not data_solicitacao:
        return jsonify({'error': 'prontuario_id, produto_id e data_solicitacao são obrigatórios'}), 400

    ds = parse_iso_date(data_solicitacao)
    if not ds:
        return jsonify({'error': 'data_solicitacao deve ser formato ISO (YYYY-MM-DD)'}), 400

    ex = Exame(
        prontuario_id=prontuario_id,
        produto_id=produto_id,
        data_solicitacao=ds,
        data_resultado=parse_iso_date(data.get('data_resultado')) if data.get('data_resultado') else None,
        resultado=data.get('resultado'),
        arquivo_url=data.get('arquivo_url'),
        observacoes=data.get('observacoes')
    )
    banco.session.add(ex)
    banco.session.commit()
    return jsonify(ex.to_dict()), 201


@app.route('/api/exames', methods=['GET'])
def listar_exames():
    items = Exame.query.all()
    return jsonify([i.to_dict() for i in items])


@app.route('/api/dados-iniciais', methods=['GET'])
def dados_iniciais():
    tutores = Tutor.query.all()
    pets = Pet.query.all()
    veterinarios = Veterinario.query.all()
    consultas = Consulta.query.all()
    # normalizar para front: keys 'tutores','pets','consultas'
    return jsonify({
        'tutores': [t.to_dict() for t in tutores],
        'pets': [p.to_dict() for p in pets],
        'veterinarios': [v.to_dict() for v in veterinarios],
        'consultas': [dict(c.to_dict(), **{"veterinario": c.veterinario.nome if c.veterinario else None, "pet_id": c.pet_id}) for c in consultas]
    })


if __name__ == '__main__':
    with app.app_context():
        banco.create_all()

        # seed mínimo para evitar erros por FK em bases novas
        if Veterinario.query.count() == 0:
            v = Veterinario(nome='Dr Padrão', crmv=f'AUTO-{int(datetime.utcnow().timestamp())}', telefone='0000')
            banco.session.add(v)

        if Tutor.query.count() == 0:
            t = Tutor(nome='Tutor Padrão', telefone='0000')
            banco.session.add(t)
            banco.session.flush()
            a = Pet(nome='Pet Padrão', especie='cão', tutor_id=t.id)
            banco.session.add(a)

        banco.session.commit()

    app.run(host='127.0.0.1', port=5000, debug=True)
