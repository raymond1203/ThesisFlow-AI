# web 컨테이너 (설계 10.7): npm ci → next build → next start. 비밀값을 받지 않는다 (NFR-09).
# 빌드 맥락은 저장소 뿌리(compose.yaml의 context: .)라서 루트 .dockerignore가 걸린다.
FROM node:24.24.0-slim AS build
# 설치·빌드 때 바깥으로 나가는 원격 수집을 끈다: Next.js, @openuidev/lang-core의 postinstall (D-72)
ENV NEXT_TELEMETRY_DISABLED=1 OPENUI_TELEMETRY_DISABLED=1 DO_NOT_TRACK=1
WORKDIR /web
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/app ./app
COPY frontend/lib ./lib
COPY frontend/next.config.mjs frontend/tsconfig.json ./
RUN npm run build && npm prune --omit=dev --no-audit --no-fund

FROM node:24.24.0-slim
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1
WORKDIR /web
COPY --from=build /web/package.json ./package.json
COPY --from=build /web/node_modules ./node_modules
COPY --from=build /web/.next ./.next
COPY --from=build /web/next.config.mjs ./next.config.mjs
EXPOSE 3000
CMD ["node", "node_modules/next/dist/bin/next", "start", "-H", "0.0.0.0", "-p", "3000"]
