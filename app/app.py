from flask import Flask, request, jsonify
import psycopg2
import os

app = Flask(__name__)

# Configurações do BD (virão de variáveis de ambiente)
DB_HOST = os.getenv('DB_HOST', 'db')
DB_NAME = os.getenv('DB_NAME', 'mydb')
DB_USER = os.getenv('DB_USER', 'user')
DB_PASS = os.getenv('DB_PASS', 'password')

# Função para conectar ao BD
def get_db_connection():
    conn = psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS)
    return conn

# Cria a tabela se não existir
conn = get_db_connection()
cur = conn.cursor()
cur.execute('''
    CREATE TABLE IF NOT EXISTS tasks (
        id SERIAL PRIMARY KEY,
        description TEXT NOT NULL
    )
''')
conn.commit()
cur.close()
conn.close()

@app.route('/tasks', methods=['GET'])
def get_tasks():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM tasks')
    tasks = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify([{'id': t[0], 'description': t[1]} for t in tasks])

@app.route('/tasks', methods=['POST'])
def add_task():
    data = request.json
    description = data.get('description')
    if not description:
        return jsonify({'error': 'Description is required'}), 400
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('INSERT INTO tasks (description) VALUES (%s)', (description,))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({'message': 'Task added'}), 201

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
