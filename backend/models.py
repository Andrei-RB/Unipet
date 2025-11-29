from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

banco = SQLAlchemy()


class Tutor(banco.Model):
    __tablename__ = "tutores"

    id = banco.Column(banco.Integer, primary_key=True)
    nome = banco.Column(banco.String(100), nullable=False)
    cpf = banco.Column(banco.String(14), unique=True)
    telefone = banco.Column(banco.String(20), nullable=False)
    email = banco.Column(banco.String(100))
    cep = banco.Column(banco.String(10))
    endereco = banco.Column(banco.String(200))
    numero = banco.Column(banco.String(10))
    complemento = banco.Column(banco.String(100))
    bairro = banco.Column(banco.String(100))
    cidade = banco.Column(banco.String(100))
    estado = banco.Column(banco.String(2))
    data_cadastro = banco.Column(banco.DateTime, default=datetime.utcnow)
    ativo = banco.Column(banco.Boolean, default=True)

    pets = banco.relationship("Pet", backref="tutor", lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "nome": self.nome,
            "cpf": self.cpf,
            "telefone": self.telefone,
            "email": self.email,
            "cep": self.cep,
            "endereco": self.endereco,
            "numero": self.numero,
            "complemento": self.complemento,
            "bairro": self.bairro,
            "cidade": self.cidade,
            "estado": self.estado,
            "ativo": self.ativo,
        }


class Veterinario(banco.Model):
    __tablename__ = "veterinarios"

    id = banco.Column(banco.Integer, primary_key=True)
    nome = banco.Column(banco.String(100), nullable=False)
    crmv = banco.Column(banco.String(20), unique=True, nullable=False)
    cpf = banco.Column(banco.String(14), unique=True)
    telefone = banco.Column(banco.String(20), nullable=False)
    email = banco.Column(banco.String(100))
    especialidade = banco.Column(banco.String(100))
    data_cadastro = banco.Column(banco.DateTime, default=datetime.utcnow)
    ativo = banco.Column(banco.Boolean, default=True)

    consultas = banco.relationship("Consulta", backref="veterinario", lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "nome": self.nome,
            "crmv": self.crmv,
            "cpf": self.cpf,
            "telefone": self.telefone,
            "email": self.email,
            "especialidade": self.especialidade,
            "ativo": self.ativo,
        }


class Pet(banco.Model):
    __tablename__ = "pets"

    id = banco.Column(banco.Integer, primary_key=True)
    tutor_id = banco.Column(banco.Integer, banco.ForeignKey("tutores.id"), nullable=False)
    nome = banco.Column(banco.String(100), nullable=False)
    especie = banco.Column(banco.String(50), nullable=False)
    raca = banco.Column(banco.String(100))
    sexo = banco.Column(banco.String(1))
    data_nascimento = banco.Column(banco.Date)
    peso = banco.Column(banco.Numeric(5,2))
    cor = banco.Column(banco.String(50))
    observacoes = banco.Column(banco.Text)
    data_cadastro = banco.Column(banco.DateTime, default=datetime.utcnow)
    ativo = banco.Column(banco.Boolean, default=True)

    consultas = banco.relationship("Consulta", backref="pet", lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "tutor_id": self.tutor_id,
            "tutor_nome": self.tutor.nome if self.tutor else None,
            "nome": self.nome,
            "especie": self.especie,
            "raca": self.raca,
            "sexo": self.sexo,
            "data_nascimento": str(self.data_nascimento) if self.data_nascimento else None,
            "peso": float(self.peso) if self.peso is not None else None,
            "cor": self.cor,
            "observacoes": self.observacoes,
            "ativo": self.ativo,
        }


class Consulta(banco.Model):
    __tablename__ = "consultas"

    id = banco.Column(banco.Integer, primary_key=True)
    pet_id = banco.Column(banco.Integer, banco.ForeignKey("pets.id"), nullable=False)
    veterinario_id = banco.Column(banco.Integer, banco.ForeignKey("veterinarios.id"), nullable=False)
    data_hora = banco.Column(banco.DateTime, nullable=False)
    motivo = banco.Column(banco.Text)
    status = banco.Column(banco.String(20), default="agendado")
    data_cadastro = banco.Column(banco.DateTime, default=datetime.utcnow)

    prontuario = banco.relationship("Prontuario", backref="consulta", uselist=False)

    def to_dict(self):
        return {
            "id": self.id,
            "pet_id": self.pet_id,
            "pet_nome": self.pet.nome if self.pet else None,
            "veterinario_id": self.veterinario_id,
            "veterinario_nome": self.veterinario.nome if self.veterinario else None,
            "data_hora": self.data_hora.isoformat(),
            "motivo": self.motivo,
            "status": self.status
        }


class Prontuario(banco.Model):
    __tablename__ = "prontuarios"

    id = banco.Column(banco.Integer, primary_key=True)
    consulta_id = banco.Column(banco.Integer, banco.ForeignKey("consultas.id"), nullable=False)
    pet_id = banco.Column(banco.Integer, banco.ForeignKey("pets.id"), nullable=False)
    veterinario_id = banco.Column(banco.Integer, banco.ForeignKey("veterinarios.id"), nullable=False)
    data_atendimento = banco.Column(banco.DateTime, default=datetime.utcnow)
    anamnese = banco.Column(banco.Text)
    exame_fisico = banco.Column(banco.Text)
    diagnostico = banco.Column(banco.Text)
    tratamento = banco.Column(banco.Text)
    prescricao = banco.Column(banco.Text)
    observacoes = banco.Column(banco.Text)

    pet = banco.relationship("Pet")
    veterinario = banco.relationship("Veterinario")

    def to_dict(self):
        return {
            "id": self.id,
            "consulta_id": self.consulta_id,
            "pet_id": self.pet_id,
            "veterinario_id": self.veterinario_id,
            "diagnostico": self.diagnostico,
            "tratamento": self.tratamento
        }


class ProdutoServico(banco.Model):
    __tablename__ = "produtos_servicos"

    id = banco.Column(banco.Integer, primary_key=True)
    tipo = banco.Column(banco.String(20))
    nome = banco.Column(banco.String(100), nullable=False)
    descricao = banco.Column(banco.Text)
    valor = banco.Column(banco.Numeric(10,2))
    estoque = banco.Column(banco.Integer, default=0)
    ativo = banco.Column(banco.Boolean, default=True)
    data_cadastro = banco.Column(banco.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "tipo": self.tipo,
            "nome": self.nome,
        }


class Vacina(banco.Model):
    __tablename__ = "vacinas"

    id = banco.Column(banco.Integer, primary_key=True)
    pet_id = banco.Column(banco.Integer, banco.ForeignKey("pets.id"), nullable=False)
    produto_id = banco.Column(banco.Integer, banco.ForeignKey("produtos_servicos.id"), nullable=False)
    veterinario_id = banco.Column(banco.Integer, banco.ForeignKey("veterinarios.id"), nullable=False)
    data_aplicacao = banco.Column(banco.Date)
    lote = banco.Column(banco.String(50))
    proxima_dose = banco.Column(banco.Date)
    observacoes = banco.Column(banco.Text)

    def to_dict(self):
        return {"id": self.id}


class Exame(banco.Model):
    __tablename__ = "exames"

    id = banco.Column(banco.Integer, primary_key=True)
    prontuario_id = banco.Column(banco.Integer, banco.ForeignKey("prontuarios.id"), nullable=False)
    produto_id = banco.Column(banco.Integer, banco.ForeignKey("produtos_servicos.id"), nullable=False)
    data_solicitacao = banco.Column(banco.Date)
    data_resultado = banco.Column(banco.Date)
    resultado = banco.Column(banco.Text)
    arquivo_url = banco.Column(banco.String(255))
    observacoes = banco.Column(banco.Text)

    def to_dict(self):
        return {"id": self.id}
