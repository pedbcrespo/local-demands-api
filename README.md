# local-demands-api

## Ideia do projeto:
Consiste em uma API que registra demandas de determinada localização.
As demandas podem ser desde problemas estruturais ate simples tarefas corriqueiras que acontecem nas localidades.
As demandas são registradas por endereço, que geralmente contam com dados detalhados como Rua, Bairro, Cidade e Estado.
Os moradores podem postar demandas em endereços distintos ao da onde moram.

## Como rodar a API

### Pré-requisitos
* Python 3.10+
* Git

### Passos para execução

1. **Clone o repositório**
2. **Crie o ambiente virtual**
	```
	python -m venv venv
	```
3. **Ative o ambiente virtual**
	(linux)
	```
	source ./venv/bin/activate
	```
	(windows)
	```
	./venv/scripts/activate
	```
4.	**instale as dependencias**
	```
	pip install -r requirements.txt
	```
5.	**Rode o projeto**
	```
	python app.py
	```

Após rodar o projeto, ao acessar ```http://127.0.0.1:5000``` um redirect envia para a pagina do Swagger. Ao executar a API diretamente, as demandas são gravadas em `instance/demands.json`. Endereços e moradores usam o banco configurado em `DATABASE_URL`; sem essa variável, a API usa SQLite local.

## Como rodar com Docker

### Pré-requisitos

* Docker instalado e em execução

### Construir e executar

Na raiz do projeto, execute:

```bash
docker compose up --build
```

Depois, acesse:

* API: `http://localhost:5000`
* Swagger: `http://localhost:5000/local-demands/docs`

O Compose define `DEMANDS_STORAGE=mongodb`: as demandas ficam no MongoDB e os dados relacionais de moradores e endereços ficam no PostgreSQL. Os volumes `postgres_data` e `mongo_data` preservam os dados entre reinicializações. Para parar os serviços:

```bash
docker compose down
```

As credenciais padrão do Compose servem para desenvolvimento local. Você pode substituí-las por variáveis de ambiente como `POSTGRES_PASSWORD` e `MONGO_INITDB_ROOT_PASSWORD`.

## Organização do projeto
A API esta organizada num modelo semelhante ao utilizado em projetos Spring Boot, ou seja, as implementações estao separadas por pastas sendo elas:
*	`config` => pasta voltada a configurações como o banco de dados em uso, assim como estabelecimento de constantes 
*	`model` => pasta onde ficam os arquivos de entidade do banco, assim como outras classes voltadas ao armazenamento das informações manipuladas.
*	`service` => pasta onde ficam as implementações das regras de negocio do projeto.
*	`repository` => pasta onde ficam as querys de manipulação do banco de dados
*	`controller` => pasta onde ficam organizadas e disponibilizadas os endpoints para acesso dos processos desenvolvidos.

## Modelagem das entidades:
O diagrama abaixo representa as relações lógicas. `Address` e `Resident` são armazenados no banco relacional; `Demand` é um documento no MongoDB ou um registro em `instance/demands.json` no modo local. Os campos `address_id` e `resident_id` do documento referenciam os registros relacionais e são validados pela API.

```mermaid
erDiagram
	ADDRESS ||--o{ RESIDENT : possui
	ADDRESS ||--o{ DEMAND : recebe
	RESIDENT ||--o{ DEMAND : registra

	ADDRESS {
		int id PK
		string street
		string district
		string city
		string state
	}

	RESIDENT {
		int id PK
		string full_name
		string phone
		int address_id FK
	}

	DEMAND {
		int id PK
		string title
		string description
		int address_id FK
		int resident_id FK
		enum status
		enum type
	}
```

### Address
Representa o endereço onde os moradores residem e onde as demandas são registradas.

| Atributo | Tipo | Obrigatório | Descrição |
| --- | --- | --- | --- |
| `id` | Integer | Sim | Identificador do endereço. |
| `street` | String | Sim | Rua do endereço. |
| `district` | String | Sim | Bairro do endereço. |
| `city` | String | Sim | Cidade do endereço. |
| `state` | String | Sim | Estado do endereço. |

### Resident
Representa o morador associado a um endereço.

| Atributo | Tipo | Obrigatório | Descrição |
| --- | --- | --- | --- |
| `id` | Integer | Sim | Identificador do morador. |
| `full_name` | String | Sim | Nome completo do morador. |
| `phone` | String | Sim | Telefone do morador. |
| `address_id` | Integer | Sim | Chave estrangeira para `Address`. |

### Demand
Representa uma demanda registrada por um morador em um endereço.

| Atributo | Tipo | Obrigatório | Descrição |
| --- | --- | --- | --- |
| `id` | Integer | Sim | Identificador da demanda. |
| `title` | String | Sim | Título da demanda. |
| `description` | String | Sim | Descrição da demanda. |
| `address_id` | Integer | Sim | Chave estrangeira para `Address`. |
| `resident_id` | Integer | Sim | Chave estrangeira para `Resident`. |
| `status` | Enum | Sim | Status atual da demanda; inicia como `PENDING`. |
| `type` | Enum | Sim | Tipo da demanda. |

### Relacionamentos
* Um `Address` pode estar associado a vários `Resident`.
* Um `Address` pode receber várias `Demand`.
* Um `Resident` pode registrar várias `Demand`.
* Toda `Demand` deve estar associada a um `Address` e a um `Resident`.


## Regras de negocio:
* [x] Todo morador pode postar uma demanda
* [x] A demanda, quando criada, tem que ter um morador e um endereço e status inicial de PENDENTE
* [x] Uma vez marcada como FINALIZADA, não pode ser mais alterada ou mesmo apagada
* [x] O registro de endereços é sempre publico
