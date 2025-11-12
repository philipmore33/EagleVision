# Seleciona imagem base Python slim para reduzir tamanho.
FROM python:3.11-slim
# Define diretório de trabalho dentro do container.
WORKDIR /app
# Copia ficheiro de dependências para o container.
COPY requirements.txt requirements.txt
# Atualiza pip e instala dependências sem cache.
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r requirements.txt
# Copia módulos partilhados para dentro do container.
COPY ../base /app/base
# Copia a aplicação FastAPI para o diretório de trabalho.
COPY app /app/app
# Define variáveis de ambiente essenciais.
ENV PYTHONPATH="/app"
# Expõe a porta utilizada pela API.
EXPOSE 8000
# Define comando padrão para iniciar a API com Uvicorn.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
