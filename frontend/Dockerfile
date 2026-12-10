# estagio 1: compila o react com o node
FROM node:22-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# estagio 2: so o nginx servindo os arquivos gerados (imagem fica menor)
FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /app/dist
EXPOSE 80
