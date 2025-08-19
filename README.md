# Cashflow Game - Jogo da Corrida dos Ratos

Uma implementação web do famoso jogo educativo Cashflow, criado por Robert Kiyosaki. Este jogo ensina conceitos de educação financeira e investimentos de forma interativa e divertida.

## 🎯 Sobre o Jogo

O Cashflow Game simula a jornada financeira de uma pessoa, desde a "Corrida dos Ratos" (onde você trabalha por dinheiro) até a "Trilha Rápida" (onde o dinheiro trabalha para você). O objetivo é escapar da corrida dos ratos construindo renda passiva suficiente para cobrir suas despesas.

## 🚀 Características

- **Interface Web Moderna**: Design responsivo e intuitivo
- **Multiplayer**: Suporte para 2-4 jogadores simultâneos
- **Tempo Real**: Atualizações automáticas do estado do jogo
- **Profissões Variadas**: 12 profissões diferentes com salários e despesas realistas
- **Investimentos Diversos**: Pequenos e grandes negócios, ações, imóveis
- **Sistema de Cartas**: Oportunidades, mercado, despesas e sonhos
- **Educação Financeira**: Aprenda sobre fluxo de caixa, ativos e passivos

## 🛠️ Tecnologias Utilizadas

### Backend
- **Python 3.11+**
- **Flask** - Framework web
- **Flask-CORS** - Suporte a requisições cross-origin
- **SQLAlchemy** - ORM para banco de dados

### Frontend
- **HTML5** - Estrutura da página
- **CSS3** - Estilização moderna com gradientes e animações
- **JavaScript (Vanilla)** - Lógica do frontend e comunicação com API
- **Font Awesome** - Ícones
- **Google Fonts** - Tipografia (Inter)

## 📦 Instalação

### Pré-requisitos
- Python 3.11 ou superior
- pip (gerenciador de pacotes Python)

### Passos para Instalação

1. **Extraia o arquivo ZIP** em uma pasta de sua escolha

2. **Navegue até a pasta do projeto**
   ```bash
   cd cashflow_game
   ```

3. **Ative o ambiente virtual**
   ```bash
   # No Linux/Mac
   source venv/bin/activate
   
   # No Windows
   venv\Scripts\activate
   ```

4. **Instale as dependências** (se necessário)
   ```bash
   pip install -r requirements.txt
   ```

5. **Execute o servidor**
   ```bash
   python src/main.py
   ```

6. **Acesse o jogo**
   Abra seu navegador e vá para: `http://localhost:5002`

## 🎮 Como Jogar

### Iniciando um Jogo

1. **Criar Novo Jogo**: Clique em "Criar Novo Jogo", digite seu nome e compartilhe o ID gerado com outros jogadores
2. **Entrar em Jogo**: Use o ID fornecido por outro jogador para entrar em uma partida existente

### Mecânicas do Jogo

#### Corrida dos Ratos
- Cada jogador recebe uma profissão aleatória com salário e despesas específicas
- Role os dados para mover-se pelo tabuleiro
- Pare em diferentes espaços para:
  - **Oportunidades**: Comprar pequenos ou grandes negócios
  - **Mercado**: Vender ativos ou receber ofertas especiais
  - **Coisas**: Pagar despesas extras (doodads)
  - **Filho**: Aumentar despesas mensais
  - **Despedido**: Pagar despesas totais
  - **Caridade**: Doar para jogar com 3 dados

#### Objetivo Principal
- **Escape da Corrida dos Ratos**: Quando sua renda passiva superar suas despesas totais
- **Trilha Rápida**: Compre seu sonho ou atinja R$50.000 de fluxo de caixa mensal

### Conceitos Financeiros

- **Fluxo de Caixa**: Renda - Despesas (deve ser positivo)
- **Ativos**: Geram renda passiva (imóveis, negócios, ações)
- **Passivos**: Geram despesas mensais (empréstimos, dívidas)
- **Renda Passiva**: Dinheiro que você recebe sem trabalhar ativamente

## 🎯 Estratégias de Vitória

1. **Foque em Ativos**: Compre investimentos que geram renda passiva
2. **Controle Despesas**: Evite "coisas" desnecessárias que aumentam gastos
3. **Use Empréstimos Sabiamente**: Pegue empréstimos apenas para comprar ativos rentáveis
4. **Diversifique**: Invista em diferentes tipos de ativos
5. **Seja Paciente**: Construir riqueza leva tempo, mesmo no jogo

## 🔧 Estrutura do Projeto

```
cashflow_game/
├── src/
│   ├── models/          # Modelos de dados do jogo
│   │   ├── game.py      # Classes principais (Jogador, Banco, Cartas)
│   │   ├── cards.py     # Dados dos cartões do jogo
│   │   └── user.py      # Modelo de usuário (SQLAlchemy)
│   ├── routes/          # Rotas da API
│   │   ├── game.py      # Endpoints do jogo
│   │   └── user.py      # Endpoints de usuário
│   ├── static/          # Arquivos estáticos do frontend
│   │   ├── index.html   # Página principal
│   │   ├── styles.css   # Estilos CSS
│   │   └── script.js    # JavaScript do frontend
│   ├── database/        # Banco de dados SQLite
│   └── main.py          # Arquivo principal do Flask
├── venv/                # Ambiente virtual Python
├── requirements.txt     # Dependências Python
└── README.md           # Este arquivo
```

## 🌐 API Endpoints

### Jogo
- `POST /api/game/create-game` - Criar novo jogo
- `POST /api/game/join-game` - Entrar em jogo
- `POST /api/game/start-game` - Iniciar jogo
- `GET /api/game/game-state/<id>` - Obter estado do jogo
- `POST /api/game/roll-dice` - Rolar dados
- `POST /api/game/draw-card` - Comprar carta
- `POST /api/game/buy-asset` - Comprar ativo
- `POST /api/game/pay-expense` - Pagar despesa
- `POST /api/game/take-loan` - Pegar empréstimo
- `POST /api/game/buy-dream` - Comprar sonho
- `POST /api/game/end-turn` - Terminar turno

## 🎨 Personalização

### Modificando Cartas
Edite o arquivo `src/models/cards.py` para:
- Adicionar novas profissões
- Criar novos investimentos
- Modificar valores e rendimentos
- Adicionar novos sonhos

### Alterando Regras
Modifique `src/models/game.py` para:
- Ajustar mecânicas de jogo
- Alterar condições de vitória
- Modificar cálculos financeiros

### Customizando Interface
Edite os arquivos em `src/static/` para:
- Alterar cores e estilos (styles.css)
- Modificar layout (index.html)
- Adicionar funcionalidades (script.js)

## 🐛 Solução de Problemas

### Erro de Porta em Uso
Se a porta 5002 estiver ocupada, altere no arquivo `src/main.py`:
```python
app.run(host='0.0.0.0', port=5003, debug=True)  # Use outra porta
```

### Problemas de CORS
Certifique-se de que o Flask-CORS está instalado:
```bash
pip install flask-cors
```

### Banco de Dados
O jogo usa SQLite por padrão. O arquivo será criado automaticamente em `src/database/app.db`.

## 📚 Recursos Educacionais

Este jogo é baseado nos ensinamentos de Robert Kiyosaki sobre educação financeira:

- **Pai Rico, Pai Pobre** - Livro fundamental sobre mentalidade financeira
- **Quadrante do Fluxo de Caixa** - Conceitos sobre diferentes formas de gerar renda
- **Guia de Investimentos** - Estratégias de investimento

## 🤝 Contribuições

Contribuições são bem-vindas! Algumas ideias:
- Adicionar mais profissões e cartas
- Implementar sistema de ranking
- Criar modo single-player com IA
- Adicionar gráficos de progresso financeiro
- Implementar sistema de conquistas

## 📄 Licença

Este projeto é para fins educacionais. O jogo original Cashflow é propriedade de Robert Kiyosaki e Rich Dad Company.

## 🎓 Valor Educacional

O Cashflow Game ensina conceitos importantes como:
- **Diferença entre Ativos e Passivos**
- **Importância da Renda Passiva**
- **Gestão de Fluxo de Caixa**
- **Estratégias de Investimento**
- **Planejamento Financeiro**
- **Tomada de Decisões Financeiras**

---

**Divirta-se aprendendo sobre finanças! 💰🎮**

