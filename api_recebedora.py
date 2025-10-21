# api_recebedora.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
import json
from datetime import datetime

# --- Configuração básica de Logging ---
logging.basicConfig(
    level=logging.INFO, # Nível de log (INFO, DEBUG, ERROR)
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.StreamHandler() # Envia logs para o terminal/console
        # Você pode adicionar um FileHandler se quiser salvar em arquivo também:
        # logging.FileHandler("api_log.log", encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# --- Inicialização do Flask ---
app = Flask(__name__)
CORS(app) # Habilita CORS para permitir requisições de origens diferentes (boa prática)

# --- Endpoint para Receber Dados do Reconhecimento Facial ---
@app.route('/api/registrar_face', methods=['POST']) # Endpoint que o script da câmera chama
def registrar_face():
    """
    Recebe os dados do script de reconhecimento facial,
    loga no terminal, tenta salvar em arquivo e responde com sucesso.
    """
    try:
        # 1. Verifica se a requisição contém JSON
        if not request.is_json:
            logger.warning("Requisição recebida sem Content-Type application/json")
            return jsonify({"error": "Content-Type deve ser application/json"}), 400

        # 2. Obtém os dados JSON
        data = request.json
        logger.info("-" * 40)
        logger.info(">>> DADOS RECEBIDOS DO SCRIPT DA CÂMERA <<<")

        # 3. Extrai os dados esperados (userId, userName, timestamp)
        user_id = data.get('userId')
        user_name = data.get('userName')
        timestamp_unix = data.get('timestamp') # Vem como timestamp UNIX

        # Converte timestamp para formato legível (opcional, mas bom para log)
        timestamp_legivel = "N/A"
        if timestamp_unix:
            try:
                timestamp_legivel = datetime.fromtimestamp(timestamp_unix).strftime('%Y-%m-%d %H:%M:%S')
            except Exception:
                logger.warning(f"Timestamp recebido inválido: {timestamp_unix}")

        # 4. Loga/Imprime os dados recebidos no terminal
        logger.info(f"  Usuário ID: {user_id}")
        logger.info(f"  Nome     : {user_name}")
        logger.info(f"  Timestamp: {timestamp_legivel} (Unix: {timestamp_unix})")
        logger.info(f"  IP Origem: {request.remote_addr}")
        # logger.debug(f"  JSON Completo: {json.dumps(data)}") # Descomente para log DEBUG

        # --- AÇÃO PRINCIPAL: SALVAR NO ARQUIVO DE LOG ---
        # <<< INSIRA O BLOCO TRY...EXCEPT AQUI >>>
        try:
            # 'a' significa append (adicionar ao final do arquivo)
            with open("registros_faciais.log", "a", encoding='utf-8') as f:
                # Cria a linha de log formatada
                log_line = f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - ID: {user_id}, Nome: {user_name}, Timestamp Unix: {timestamp_unix}\n"
                f.write(log_line) # Escreve no arquivo
            logger.info("Dados também registrados em registros_faciais.log") # Informa no console que salvou
        except Exception as e:
            # Se der erro ao salvar no arquivo, apenas loga o erro no console
            logger.error(f"Erro ao escrever no arquivo de log (registros_faciais.log): {e}")
        # <<< FIM DO BLOCO TRY...EXCEPT >>>
        # ---------------------------------------------------------

        # 5. Responde com sucesso para o script da câmera
        response_data = {
            "message": f"Dados recebidos para usuario '{user_name}' (ID: {user_id})",
            "status": "success",
            "server_timestamp": datetime.now().isoformat()
        }
        logger.info(">>> Enviando resposta de sucesso para a câmera...")
        logger.info("-" * 40)

        return jsonify(response_data), 200

    except Exception as e:
        # Este except captura erros gerais da função (ex: erro ao ler JSON)
        logger.error(f"Erro inesperado no endpoint /api/registrar_face: {e}", exc_info=True)
        return jsonify({"error": "Erro interno no servidor"}), 500

# --- Endpoint de Status (Opcional, mas útil) ---
@app.route('/status', methods=['GET'])
def status():
    """Verifica se a API está online"""
    logger.info("Requisição GET recebida em /status")
    return jsonify({
        "status": "API Recebedora Online",
        "timestamp": datetime.now().isoformat()
        }), 200

# --- Execução da API ---
if __name__ == '__main__':
    host = 'localhost'
    port = 8080 # Porta padrão que o script da câmera espera
    logger.info("="*50)
    logger.info(f"Iniciando API Recebedora em http://{host}:{port}")
    logger.info(f"Endpoint principal: POST http://{host}:{port}/api/registrar_face")
    logger.info(f"Endpoint de status: GET http://{host}:{port}/status")
    logger.info("Aguardando conexões do script de reconhecimento facial...")
    logger.info("="*50)
    # Executa o servidor Flask
    # debug=False é recomendado para estabilidade, True para desenvolvimento (reinicia automaticamente)
    app.run(host=host, port=port, debug=False)