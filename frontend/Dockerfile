# AS build 表示给这个阶段起名
FROM node:24-alpine AS build

WORKDIR /services

COPY package.json package-lock.json ./

RUN npm ci --registry=https://registry.npmmirror.com

COPY . .
RUN npm run build

FROM caddy:2-alpine
COPY --from=build /services/dist /dist

# 这个 dockerfile 最终只会构建出一个以 caddy 为基础的 Caddy 镜像
# 不会构建出 node 镜像或第二个镜像