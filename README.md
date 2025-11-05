# Sistema de Gerenciamento de Clínica Veterinária

Este projeto é um sistema simples para gerenciar Tutores, Pets e Consultas de uma clínica veterinária. Foi desenvolvido para uso local com SQLite e já preparado para deploy em produção utilizando PostgreSQL.

Funcionalidades principais
- CRUD de Tutores
- CRUD de Pets
- CRUD de Consultas (criar e listar; exclusão de consultas)
- Endpoint otimizado `/api/dados-iniciais` que retorna tutores, pets e consultas em um único payload

Stack de tecnologias
- Frontend: HTML5, CSS3 e JavaScript (ES6) puros
- Backend: Python 3.10+, Flask, Flask-SQLAlchemy, Flask-CORS
- Produção: gunicorn + PostgreSQL (psycopg2)
- Gestão de variáveis de ambiente: python-dotenv

Estrutura do projeto
```
/UNIPET
├── /backend
│   ├── /instance
│   ├── app.py
│   ├── models.py
│   ├── requirements.txt
│   └── .env
├── /frontend
│   ├── index.html
│   ├── style.css
│   └── app.js
├── .gitignore
└── README.md
```

Configuração local (desenvolvimento)
1. Crie e ative um ambiente virtual (recomendado):

	Windows PowerShell

	```powershell
	python -m venv .venv; .\.venv\Scripts\Activate.ps1
	```

2. Instale dependências (pasta backend):

	```powershell
	pip install -r backend\requirements.txt
	```

3. Variáveis de ambiente locais: o arquivo `backend/.env` já contém uma configuração para SQLite:

	DATABASE_URL="sqlite:///instance/clinic.db"

4. Rodar o backend em modo desenvolvimento:

	```powershell
	cd backend; python app.py
	```

5. Abrir o frontend: abra `frontend/index.html` no navegador (ou sirva com um servidor estático simples).

Deploy (produção) — notas rápidas
- Configure a variável de ambiente `DATABASE_URL` apontando para seu banco PostgreSQL (ex: postgres://user:pass@host:5432/dbname). O código automaticamente ajusta `postgres://` para `postgresql://` quando necessário.
- Use Gunicorn para servir a app WSGI: `gunicorn -w 4 -b 0.0.0.0:8000 app:app` (em configuração de deployment a partir da pasta `backend`).
- Garanta que `psycopg2-binary` esteja instalado no ambiente de produção.

Próximos passos sugeridos
- Adicionar autenticação e controle de acesso
- Validar inputs com Marshmallow ou WTForms
- Adicionar testes automatizados
- Preparar Dockerfile e pipeline CI/CD (ex: GitHub Actions)

