FROM node:22-alpine
WORKDIR /app
COPY server.js kraterkrieg.html favicon.ico manifest.webmanifest ./
COPY icons ./icons
COPY music ./music
# Sounds: nur die OGG-Dateien (WAV-Master werden per .dockerignore ausgeschlossen)
COPY sounds ./sounds
RUN mkdir logs && chown node:node logs
USER node
ENV PORT=8080
EXPOSE 8080
CMD ["node", "server.js"]
