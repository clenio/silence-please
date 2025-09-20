#!/bin/bash

# Script para gerar release e fórmula do Homebrew
set -e

VERSION="1.0.0"
REPO_URL="https://github.com/clenio/silence-please"

echo "🍺 Preparando release para Homebrew..."

# 1. Criar tarball
echo "📦 Criando tarball..."
tar -czf "silence-please-${VERSION}.tar.gz" \
    --exclude='.git*' \
    --exclude='dist' \
    --exclude='build' \
    --exclude='*.pyc' \
    --exclude='__pycache__' \
    --exclude='.DS_Store' \
    --exclude='homebrew-release.sh' \
    .

# 2. Calcular SHA256
echo "🔐 Calculando SHA256..."
SHA256=$(shasum -a 256 "silence-please-${VERSION}.tar.gz" | cut -d' ' -f1)
echo "SHA256: $SHA256"

# 3. Atualizar fórmula com SHA256 correto
echo "📝 Atualizando fórmula..."
sed -i '' "s/REPLACE_WITH_ACTUAL_SHA256/${SHA256}/g" silence-please.rb

# 4. Criar diretório para tap
mkdir -p homebrew-tap/Formula

# 5. Copiar fórmula para o tap
cp silence-please.rb homebrew-tap/Formula/

echo "✅ Release preparado!"
echo ""
echo "📋 Próximos passos:"
echo "1. Fazer upload do arquivo silence-please-${VERSION}.tar.gz para o GitHub Release"
echo "2. Criar repositório homebrew-tap no GitHub"
echo "3. Fazer push da pasta homebrew-tap/ para o repositório"
echo "4. Usuários poderão instalar com:"
echo "   brew tap clenio/tap"
echo "   brew install silence-please"
echo ""
echo "📁 Arquivos gerados:"
echo "  - silence-please-${VERSION}.tar.gz (para GitHub Release)"
echo "  - homebrew-tap/Formula/silence-please.rb (para homebrew-tap repo)"