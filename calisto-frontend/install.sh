#!/bin/bash

# Colores para output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
echo "╔════════════════════════════════════════════════╗"
echo "║        CALISTO IA - INSTALACIÓN FRONTEND      ║"
echo "║     Sistema de Entrevistas Conversacionales   ║"
echo "╚════════════════════════════════════════════════╝"
echo -e "${NC}"

# Verificar Node.js
echo -e "${BLUE}🔍 Verificando Node.js...${NC}"
if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js no está instalado${NC}"
    echo "Por favor instala Node.js 18+ desde https://nodejs.org/"
    exit 1
fi

NODE_VERSION=$(node -v)
echo -e "${GREEN}✅ Node.js $NODE_VERSION detectado${NC}"

# Verificar npm
if ! command -v npm &> /dev/null; then
    echo -e "${RED}❌ npm no está instalado${NC}"
    exit 1
fi

NPM_VERSION=$(npm -v)
echo -e "${GREEN}✅ npm $NPM_VERSION detectado${NC}"

# Instalar dependencias
echo -e "${BLUE}📦 Instalando dependencias...${NC}"
npm install

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Dependencias instaladas correctamente${NC}"
else
    echo -e "${RED}❌ Error al instalar dependencias${NC}"
    exit 1
fi

# Configurar variables de entorno
if [ ! -f .env ]; then
    echo -e "${BLUE}⚙️  Configurando variables de entorno...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✅ Archivo .env creado${NC}"
    echo -e "${BLUE}📝 Edita el archivo .env para configurar la URL de tu backend${NC}"
else
    echo -e "${GREEN}✅ Archivo .env ya existe${NC}"
fi

echo ""
echo -e "${GREEN}"
echo "╔════════════════════════════════════════════════╗"
echo "║          ✅ INSTALACIÓN COMPLETADA             ║"
echo "╚════════════════════════════════════════════════╝"
echo -e "${NC}"

echo -e "${BLUE}🚀 Para iniciar el servidor de desarrollo:${NC}"
echo "   npm run dev"
echo ""
echo -e "${BLUE}🌐 La aplicación estará disponible en:${NC}"
echo "   http://localhost:3000"
echo ""
echo -e "${BLUE}📚 Comandos disponibles:${NC}"
echo "   npm run dev       - Iniciar servidor de desarrollo"
echo "   npm run build     - Compilar para producción"
echo "   npm run preview   - Vista previa de producción"
echo ""
echo -e "${BLUE}⚙️  Configuración:${NC}"
echo "   Edita .env para cambiar la URL del backend"
echo "   Backend por defecto: http://localhost:8000"
echo ""
