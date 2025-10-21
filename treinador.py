# treinador.py
import cv2
import os
import numpy as np
from PIL import Image # Python Imaging Library

print("[INFO] Iniciando o script de treinamento...")

# Caminho para a pasta com as faces
path = 'dataset'
if not os.path.exists(path):
    print(f"[ERRO] A pasta '{path}' não foi encontrada. Crie-a e adicione as imagens.")
    exit()

# Carrega o reconhecedor LBPH
recognizer = cv2.face.LBPHFaceRecognizer_create()
# Carrega o classificador de face (o mesmo que você já tem)
detector = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")
if detector.empty():
    print("[ERRO CRÍTICO] Falha ao carregar 'haarcascade_frontalface_default.xml'. Verifique o arquivo.")
    exit()
else:
    print("[INFO] Haar Cascade carregado com sucesso.")

# Função para pegar as imagens e os labels (IDs)
def getImagesAndLabels(path):
    imagePaths = [os.path.join(path, f) for f in os.listdir(path) if not f.startswith('.')] # Ignora arquivos ocultos
    faceSamples = []
    ids = []
    processed_files = 0

    print(f"[INFO] Lendo imagens da pasta '{path}'...")

    for imagePath in imagePaths:
        try:
            # Converte para tons de cinza
            PIL_img = Image.open(imagePath).convert('L')
            img_numpy = np.array(PIL_img, 'uint8')

            # Extrai o ID do usuário do nome do arquivo (ex: User.1.1.jpg -> ID = 1)
            filename = os.path.split(imagePath)[-1]
            id_str = filename.split(".")[1]
            id = int(id_str)

            # Detecta a face na imagem de treinamento
            faces = detector.detectMultiScale(img_numpy)

            for (x, y, w, h) in faces:
                # Adiciona a região da face (ROI) e o ID correspondente
                faceSamples.append(img_numpy[y:y+h, x:x+w])
                ids.append(id)
                processed_files += 1
                # Mostra o progresso a cada 10 arquivos
                if processed_files % 10 == 0:
                   print(f"\r[INFO] Processando arquivo {processed_files}/{len(imagePaths)}...", end="")


        except Exception as e:
            print(f"\n[AVISO] Erro ao processar o arquivo {imagePath}: {e}. Ignorando.")
            continue

    print(f"\n[INFO] Leitura de imagens concluída. {len(faceSamples)} faces encontradas.")
    return faceSamples, ids

print("[INFO] Preparando dados para treinamento...")
faces, ids = getImagesAndLabels(path)

if not faces:
    print("[ERRO] Nenhuma face encontrada no dataset ou falha ao processar imagens. Verifique a pasta 'dataset' e os nomes dos arquivos (padrão: User.ID.Numero.jpg).")
else:
    print(f"\n[INFO] Treinando o modelo com {len(faces)} faces...")
    # Treina o modelo LBPH
    recognizer.train(faces, np.array(ids))

    # Cria a pasta 'trainer' se ela não existir
    if not os.path.exists('trainer'):
        os.makedirs('trainer')
        print("[INFO] Pasta 'trainer' criada.")

    # Salva o modelo treinado dentro da pasta 'trainer'
    model_path = os.path.join('trainer', 'trainer.yml')
    recognizer.write(model_path)

    print(f"[INFO] Modelo treinado com {len(np.unique(ids))} usuários diferentes.")
    print(f"[INFO] Modelo salvo como '{model_path}'.")

print("[INFO] Script de treinamento finalizado.")