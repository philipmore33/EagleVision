# Seleciona imagem base Python slim para o worker.
FROM python:3.11-slim
# Define diretório de trabalho padrão.
WORKDIR /app
# Copia dependências partilhadas do container API.
COPY ../api/requirements.txt requirements.txt
# Instala dependências necessárias para o worker.
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r requirements.txt
# Copia módulos partilhados para reutilização.
COPY ../base /app/base
# Copia serviços da API necessários para operações Pinecone.
COPY ../api/app/services /app/services
# Copia o script do worker para o container.
COPY worker.py /app/worker.py
# Define variável PYTHONPATH para localizar módulos partilhados.
ENV PYTHONPATH="/app"
# Define comando padrão ao iniciar o container.
CMD ["python", "worker.py"]
