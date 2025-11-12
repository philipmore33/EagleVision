# Seleciona imagem node oficial como base.
FROM node:18-alpine
# Define diretório de trabalho dentro do container.
WORKDIR /app
# Copia package.json para instalar dependências.
COPY package.json package.json
# Copia package-lock.json se existir para otimizar cache.
RUN npm install
# Copia restante código fonte para dentro do container.
COPY . .
# Constrói a versão otimizada do frontend.
RUN npm run build
# Expõe a porta usada pelo servidor de desenvolvimento.
EXPOSE 5173
# Define comando padrão para ambiente de desenvolvimento.
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "5173"]
