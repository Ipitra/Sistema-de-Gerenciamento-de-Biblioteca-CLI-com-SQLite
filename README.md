# 🗄️ Sistema de Base de Dados e Aplicação Python (`3824`)

![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python&logoColor=white)
![Database](https://img.shields.io/badge/Database-SQLite%20%2F%20SQLAlchemy-green?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Concluído-brightgreen?style=for-the-badge)

Uma aplicação estruturada em **Python** focada na gestão de bases de dados, contendo módulos dedicados à inicialização, modelagem de dados e execução principal do sistema.

---

## 🎯 Qual problema resolve?
Gerenciar a inicialização, conexão e manipulação de uma base de dados relacional de forma estruturada e limpa muitas vezes exige código repetitivo e desorganizado. Este projeto resolve essa necessidade ao fornecer uma arquitetura modular em Python, separando a lógica de configuração da base de dados, a inicialização e o fluxo principal da aplicação.

---

## 🚀 Funcionalidades

* **Inicialização da Base de Dados (`init_db.py`):** Script dedicado a configurar, criar e popular estruturas iniciais da base de dados.
* **Módulo de Dados (`database.py`):** Gerenciamento de conexões, modelos e operações com a base de dados de forma centralizada.
* **Execução Principal (`main.py`):** Ponto de entrada central para gerir a lógica de funcionamento e o fluxo da aplicação.

---

## 📂 Estrutura do Repositório

* `init_db.py` — Script de inicialização e configuração inicial da base de dados
* `database.py` — Módulo responsável pela gestão de modelos, conexões e operações de dados
* `main.py` — Script principal de execução da aplicação[cite: 16]

---

## 🛠️ Como Usar

### Pré-requisitos
* Ter o **Python** (versão 3.x) instalado na sua máquina.

### Passo a passo

1. Baixe e descompacte o arquivo do projeto (`3824.zip`).
2. Abra o terminal na pasta raiz onde os arquivos estão salvos.
3. Inicialize a base de dados executando o script correspondente:
   ```bash
   python init_db.py
