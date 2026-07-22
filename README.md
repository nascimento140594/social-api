# Social Media API

Uma API REST desenvolvida com Django REST Framework para uma plataforma de mídia social.

## Funcionalidades

- Cadastro de usuários
- Autenticação com JWT
- CRUD de Posts
- Curtir e descurtir posts
- Seguir e deixar de seguir usuários
- Feed personalizado
- Pesquisa de posts
- Filtros por autor
- Ordenação por data
- Paginação
- Documentação Swagger/OpenAPI

## Tecnologias

- Python 3.11
- Django 5
- Django REST Framework
- Simple JWT
- drf-spectacular
- django-filter
- SQLite

## Instalação

Clone o repositório:

```bash
git clone https://github.com/SEU-USUARIO/social-api.git
```

Entre na pasta do projeto:

```bash
cd social-api
```

Crie um ambiente virtual:

```bash
python -m venv .venv
```

Ative o ambiente virtual.

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

Execute as migrações:

```bash
python manage.py migrate
```

Crie um superusuário (opcional):

```bash
python manage.py createsuperuser
```

Execute o servidor:

```bash
python manage.py runserver
```

## Autenticação

Obter token JWT:

```
POST /api/token/
```

Atualizar token:

```
POST /api/token/refresh/
```

## Documentação

Swagger:

```
http://127.0.0.1:8000/api/schema/swagger-ui/
```

OpenAPI Schema:

```
http://127.0.0.1:8000/api/schema/
```

## Principais Endpoints

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/api/users/register/` | Registrar usuário |
| POST | `/api/token/` | Login |
| GET/POST | `/api/posts/` | Listar e criar posts |
| GET | `/api/posts/feed/` | Feed personalizado |
| POST | `/api/posts/{id}/like/` | Curtir post |
| DELETE | `/api/posts/{id}/unlike/` | Remover curtida |
| GET | `/api/follows/` | Listar seguidores |

## Filtros

Pesquisar:

```
/api/posts/?search=texto
```

Filtrar por autor:

```
/api/posts/?author=1
```

Ordenar:

```
/api/posts/?ordering=-created_at
```

## Executando os testes

```bash
python manage.py test
```

Resultado esperado:

```
Found 41 test(s).

Ran 41 tests

OK
```

## Autor

Matheus Araujo Nascimento

## License

This project was developed for educational purposes.
