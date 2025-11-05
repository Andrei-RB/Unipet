from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# Instância única do SQLAlchemy usada pelo app
banco = SQLAlchemy()


class Tutor(banco.Model):
    __tablename__ = 'tutor'
    id = banco.Column(banco.Integer, primary_key=True)
    nome = banco.Column(banco.String(100), nullable=False)
    telefone = banco.Column(banco.String(20), nullable=False)
    pets = banco.relationship('Pet', backref='tutor',
                              lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'telefone': self.telefone
        }


class Pet(banco.Model):
    __tablename__ = 'pet'
    id = banco.Column(banco.Integer, primary_key=True)
    nome = banco.Column(banco.String(100), nullable=False)
    especie = banco.Column(banco.String(50), nullable=False)
    raca = banco.Column(banco.String(50))
    tutor_id = banco.Column(
        banco.Integer, banco.ForeignKey('tutor.id'), nullable=False)
    consultas = banco.relationship(
        'Consulta', backref='pet', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'especie': self.especie,
            'raca': self.raca,
            'tutor_id': self.tutor_id
        }


class Consulta(banco.Model):
    __tablename__ = 'consulta'
    id = banco.Column(banco.Integer, primary_key=True)
    data_hora = banco.Column(
        banco.DateTime, nullable=False, default=datetime.utcnow)
    descricao = banco.Column(banco.Text, nullable=True)
    veterinario = banco.Column(banco.String(100), nullable=False)
    pet_id = banco.Column(
        banco.Integer, banco.ForeignKey('pet.id'), nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'data_hora': self.data_hora.isoformat() if self.data_hora else None,
            'descricao': self.descricao,
            'veterinario': self.veterinario,
            'pet_id': self.pet_id
        }
