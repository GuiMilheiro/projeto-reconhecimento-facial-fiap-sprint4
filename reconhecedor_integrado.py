# reconhecedor_integrado_async.py
import cv2
import requests
import json
import time
import os
import threading # 1. Importar o módulo threading

print("Script de Reconhecimento (com API em Thread) iniciado...")

# --- Configuração da API ---
URL_API_PRINCIPAL = "http://localhost:8080/api/registrar_face" 
print(f"[CONFIG] URL da API definida como: {URL_API_PRINCIPAL}")

# --- Configuração do Reconhecimento ---
cascade_path = 'haarcascade_frontalface_default.xml'
trainer_path = os.path.join('trainer', 'trainer.yml')

face_cascade = cv2.CascadeClassifier(cascade_path)
if face_cascade.empty():
    print(f"ERRO CRÍTICO: '{cascade_path}' não carregado.")
    exit()
else:
    print("[INFO] Haar Cascade carregado.")

recognizer = cv2.face.LBPHFaceRecognizer_create()
if not os.path.exists(trainer_path):
    print(f"ERRO CRÍTICO: Modelo treinado '{trainer_path}' não encontrado.")
    print("          Execute 'treinador.py' primeiro.")
    exit()

try:
    recognizer.read(trainer_path)
    print(f"[INFO] Modelo '{trainer_path}' carregado.")
except cv2.error as e:
    print(f"ERRO CRÍTICO: Falha ao carregar '{trainer_path}'. Erro: {e}")
    exit()

# !! AJUSTE OS NOMES CONFORME SEU DATASET !!
names = ["Desconhecido", "Guilherme", "Pessoa 2", "Pessoa 3"]
print(f"[CONFIG] Mapeamento de IDs: {names}")

# --- Função de Integração (será executada na thread) ---
def enviar_reconhecimento_para_api(user_id, user_name):
    """Envia dados para a API principal."""
    dados = {
        "userId": user_id,
        "userName": user_name,
        "timestamp": time.time()
    }
    try:
        # A thread que executa esta função fará o print
        print(f"\n[Thread API] Enviando dados para {URL_API_PRINCIPAL}: {dados}")
        response = requests.post(URL_API_PRINCIPAL, json=dados, timeout=10) # Timeout aumentado para 10s

        if response.status_code == 200:
            print(f"[Thread API] Sucesso! Resposta: {response.json()}")
            # Aqui você poderia, se quisesse, atualizar um status global ou logar em arquivo
        else:
            print(f"[Thread API ERRO] Falha. Status: {response.status_code}. Resposta: {response.text}")

    except requests.exceptions.ConnectionError:
        print(f"[Thread API ERRO] Não foi possível conectar à API em {URL_API_PRINCIPAL}.")
    except requests.exceptions.Timeout:
        print(f"[Thread API ERRO] Timeout ao conectar com a API.")
    except requests.exceptions.RequestException as e:
        print(f"[Thread API ERRO] Erro na requisição: {e}")
    # A thread termina aqui automaticamente após a execução da função

# --- Inicialização da Câmera ---
print("[INFO] Acessando a webcam (indice 0)...")
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("ERRO CRÍTICO: Não foi possível acessar a câmera.")
    exit()
else:
    print("[INFO] Webcam acessada.")

print("\n[INFO] Iniciando loop...")
print("       Pressione 'q' para sair.")

# Controle de spam
ultimo_id_reconhecido = None
tempo_ultimo_envio = 0
intervalo_envio_api = 10 # Segundos

# --- Loop Principal ---
while True:
    ret, frame = cap.read()
    if not ret:
        print("[ERRO] Falha ao capturar frame.")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(
        gray, scaleFactor=1.2, minNeighbors=5, minSize=(30, 30)
    )

    cor_retangulo = (0, 255, 0) # Verde padrão

    for (x, y, w, h) in faces:
        roi_gray = gray[y:y+h, x:x+w]
        id_predito, confidence = -1, 100 # Valores padrão caso a predição falhe

        try:
             id_predito, confidence = recognizer.predict(roi_gray)
        except cv2.error as e:
             # Ignora erros de predição silenciosamente ou loga se preferir
             # print(f"[AVISO] Erro na predição: {e}")
             continue # Pula esta face

        conf_threshold = 80 # !! Ajuste se necessário !!
        user_name = "Desconhecido"
        user_id = 0
        texto_conf = ""

        if confidence < conf_threshold:
            try:
                user_name = names[id_predito]
                user_id = id_predito
                texto_conf = f" {round(100 - confidence)}%"
            except IndexError:
                user_name = "ID Desconhecido"
                user_id = 0
                texto_conf = " ?"
        else:
             texto_conf = f" {round(100 - confidence)}%" # Mostra baixa confiança


        # --- Integração com API em Thread ---
        agora = time.time()
        if user_id != 0 and (user_id != ultimo_id_reconhecido or agora - tempo_ultimo_envio > intervalo_envio_api):
            print(f"[Loop Principal] Rosto de '{user_name}' detectado. Iniciando envio para API em background...")

            # 2. Criar a thread
            #    target=função_a_executar, args=(argumentos_da_função,)
            #    daemon=True faz com que a thread feche se o programa principal fechar
            api_thread = threading.Thread(
                target=enviar_reconhecimento_para_api,
                args=(user_id, user_name),
                daemon=True
            )
            # 3. Iniciar a thread (ela roda em paralelo)
            api_thread.start()

            # Atualiza controle de spam IMEDIATAMENTE (não espera a API)
            ultimo_id_reconhecido = user_id
            tempo_ultimo_envio = agora

            # Mudar a cor para indicar que uma tentativa de envio foi iniciada (Amarelo)
            # Nota: Não podemos mais mudar a cor baseado no *sucesso* da API aqui,
            # porque a resposta da API virá depois, na outra thread.
            cor_retangulo = (0, 255, 255) # Amarelo = Enviando
        else:
             # Se não enviou para API (desconhecido ou spam), usa a cor padrão
             cor_retangulo = (0, 255, 0) # Verde = Detectado/Reconhecido

        # Desenha retângulo (cor pode ter mudado se enviou para API)
        cv2.rectangle(frame, (x, y), (x+w, y+h), cor_retangulo, 2)
        # Escreve o nome/confiança
        texto_display = f"{user_name}{texto_conf}"
        cv2.putText(frame, texto_display, (x+5, y-5), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)


    # Mostra o frame (NÃO VAI MAIS CONGELAR por causa da API)
    cv2.imshow("Reconhecimento Facial Async (Pressione 'q' para sair)", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("[INFO] Tecla 'q' pressionada. Encerrando...")
        break

# --- Limpeza Final ---
print("[INFO] Saindo do loop...")
cap.release()
print("[INFO] Webcam liberada.")
cv2.destroyAllWindows()
print("[INFO] Janelas fechadas.")
print("Script finalizado.")