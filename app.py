from flask import Flask, render_template, redirect, url_for, session
import qrcode
import os
import socket

app = Flask(__name__)
app.secret_key = 'chave_secreta_super_segura' # Necessário para usar sessões

# Configuração da fila na memória
fila = []
contador_senha = 0

def get_local_ip():
    """Descobre o IP local da máquina para o QR Code funcionar no celular."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 1))
        IP = s.getsockname()[0]
    except Exception:
        IP = '127.0.0.1'
    finally:
        s.close()
    return IP

@app.route('/')
def index():
    global fila
    ip = get_local_ip()
    # URL que o celular vai acessar ao ler o QR Code
    url_fila = f"http://{ip}:5000/entrar"
    
    # Garante que a pasta static existe e gera o QR Code
    os.makedirs('static', exist_ok=True)
    qr = qrcode.make(url_fila)
    qr.save(os.path.join('static', 'qrcode.png'))
    
    # Mostra quem é o próximo a ser atendido
    proximo_cliente = fila[0] if fila else "Ninguém na fila"
    
    return render_template('index.html', url=url_fila, total=len(fila), proximo=proximo_cliente)

@app.route('/entrar')
def entrar():
    global contador_senha, fila
    
    # Se o usuário ainda não tem uma senha nesta sessão, gera uma nova
    if 'senha' not in session:
        contador_senha += 1
        session['senha'] = contador_senha
        fila.append(contador_senha)
    
    # Verifica a posição atual do usuário na fila
    if session['senha'] in fila:
        posicao = fila.index(session['senha']) + 1
        return render_template('queue.html', senha=session['senha'], posicao=posicao)
    else:
        return render_template('queue.html', senha=session['senha'], posicao=None, mensagem="Você já foi atendido!")

@app.route('/proximo')
def proximo():
    global fila
    # Administrador chama o próximo da fila
    if fila:
        fila.pop(0)
    return redirect(url_for('index'))

@app.route('/limpar')
def limpar():
    global fila, contador_senha
    fila = []
    contador_senha = 0
    return redirect(url_for('index'))

if __name__ == '__main__':
    # host='0.0.0.0' permite que outros dispositivos na mesma rede acessem o site
    app.run(host='0.0.0.0', port=5000, debug=True)